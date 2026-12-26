"""Runs the game on a Windows desktop that is never shown, so test windows and sound never disturb anyone."""
import ctypes
import msvcrt
import os
import subprocess
import tempfile
from ctypes import wintypes

GENERIC_ALL = 0x10000000
USE_STANDARD_HANDLES = 0x100
UNICODE_ENVIRONMENT = 0x400
NO_CONSOLE_WINDOW = 0x08000000
WAIT_TIMED_OUT = 0x102


class StartupInfo(ctypes.Structure):
    _fields_ = [("cb", wintypes.DWORD), ("reserved", wintypes.LPWSTR), ("desktop", wintypes.LPWSTR),
                ("title", wintypes.LPWSTR), *[(name, wintypes.DWORD) for name in
                ("x", "y", "width", "height", "columns", "rows", "fill", "flags")],
                ("show", wintypes.WORD), ("reserved_size", wintypes.WORD), ("reserved_bytes", ctypes.c_void_p),
                ("stdin", wintypes.HANDLE), ("stdout", wintypes.HANDLE), ("stderr", wintypes.HANDLE)]


class ProcessInfo(ctypes.Structure):
    _fields_ = [("process", wintypes.HANDLE), ("thread", wintypes.HANDLE),
                ("process_id", wintypes.DWORD), ("thread_id", wintypes.DWORD)]


user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
user32.CreateDesktopW.restype = wintypes.HANDLE
user32.CreateDesktopW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR, ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD,
                                  ctypes.c_void_p]
user32.CloseDesktop.argtypes = [wintypes.HANDLE]
kernel32.CreateProcessW.argtypes = [wintypes.LPCWSTR, wintypes.LPWSTR, ctypes.c_void_p, ctypes.c_void_p, wintypes.BOOL,
                                    wintypes.DWORD, ctypes.c_void_p, wintypes.LPCWSTR, ctypes.c_void_p, ctypes.c_void_p]
kernel32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
kernel32.GetExitCodeProcess.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
kernel32.CloseHandle.argtypes = [wintypes.HANDLE]


def run(command: list[str], timeout: int, env: dict[str, str]) -> tuple[int | None, bytes]:
    """Returns the exit code, or None if it was stopped for taking too long, and everything it printed."""
    name = f"bellwake-check-{os.getpid()}"
    desktop = user32.CreateDesktopW(name, None, None, 0, GENERIC_ALL, None)
    if not desktop:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        with tempfile.TemporaryFile() as printed, open(os.devnull, "rb") as nothing:
            code = _run(command, timeout, env, name, printed.fileno(), nothing.fileno())
            printed.seek(0)
            return code, printed.read()
    finally:
        user32.CloseDesktop(desktop)


def _run(command: list[str], timeout: int, env: dict[str, str], desktop: str, output: int, source: int) -> int | None:
    handles = [msvcrt.get_osfhandle(source), msvcrt.get_osfhandle(output)]
    for handle in handles:
        os.set_handle_inheritable(handle, True)
    start = StartupInfo(cb=ctypes.sizeof(StartupInfo), desktop=desktop, flags=USE_STANDARD_HANDLES,
                        stdin=handles[0], stdout=handles[1], stderr=handles[1])
    process = ProcessInfo()
    line = ctypes.create_unicode_buffer(subprocess.list2cmdline(command))
    block = ctypes.create_unicode_buffer("".join(f"{key}={value}\0" for key, value in env.items()) + "\0")
    if not kernel32.CreateProcessW(None, line, None, None, True, UNICODE_ENVIRONMENT | NO_CONSOLE_WINDOW, block, None,
                                   ctypes.byref(start), ctypes.byref(process)):
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        if kernel32.WaitForSingleObject(process.process, timeout * 1000) == WAIT_TIMED_OUT:
            # With everything it started: Godot's console program runs the game as a second process.
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(process.process_id)], capture_output=True)
            kernel32.WaitForSingleObject(process.process, 5000)
            return None
        code = wintypes.DWORD()
        kernel32.GetExitCodeProcess(process.process, ctypes.byref(code))
        return code.value
    finally:
        kernel32.CloseHandle(process.thread)
        kernel32.CloseHandle(process.process)
