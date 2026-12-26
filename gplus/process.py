"""Own child lifetime. Do not deliver a prompt until containment succeeds."""
import ctypes
import os
import signal
import subprocess
import threading
import time


def windows_group(proc):
    from ctypes import wintypes as w

    class Limits(ctypes.Structure):
        _fields_ = [
            ("per_process", ctypes.c_int64), ("per_job", ctypes.c_int64),
            ("flags", w.DWORD), ("minimum", ctypes.c_size_t), ("maximum", ctypes.c_size_t),
            ("process_limit", w.DWORD), ("affinity", ctypes.c_size_t),
            ("priority", w.DWORD), ("scheduling", w.DWORD),
            ("io_counters", ctypes.c_uint64 * 6), ("memory", ctypes.c_size_t * 4)]

    api = ctypes.WinDLL("kernel32", use_last_error=True)
    create = api.CreateJobObjectW
    create.restype = w.HANDLE
    set_info = api.SetInformationJobObject
    set_info.argtypes = [w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD]
    assign = api.AssignProcessToJobObject
    assign.argtypes = [w.HANDLE, w.HANDLE]
    close = api.CloseHandle
    close.argtypes = [w.HANDLE]
    job = create(None, None)
    if not job:
        raise ctypes.WinError(ctypes.get_last_error())
    limits = Limits()
    limits.flags = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
    if not set_info(job, 9, ctypes.byref(limits), ctypes.sizeof(limits)) or not assign(job, int(proc._handle)):
        error = ctypes.get_last_error()
        close(job)
        raise ctypes.WinError(error)
    return lambda: close(job)


def dispatch(argv, folder, env, out, payload, stop, timeout, stderr=subprocess.DEVNULL):
    proc = subprocess.Popen(argv, cwd=folder, env=env, stdin=subprocess.PIPE, stdout=out,
                            stderr=stderr, start_new_session=os.name != "nt")
    release = None
    writer = None
    errors = []

    def send():
        try:
            with proc.stdin:
                proc.stdin.write(payload)
        except OSError as error:
            errors.append(error)
    try:
        if os.name == "nt":
            release = windows_group(proc)
        if stop.is_set():
            raise TimeoutError("cancelled")
        writer = threading.Thread(target=send, daemon=True)
        writer.start()
        end = time.monotonic() + timeout
        while proc.poll() is None:
            if stop.wait(.1) or time.monotonic() >= end or out.tell() > 524288 or (
                    hasattr(stderr, "tell") and stderr.tell() > 524288):
                raise TimeoutError("cancelled, timed out or exceeded output budget")
    finally:
        if release:
            release()
        elif os.name != "nt":
            try:
                os.killpg(proc.pid,signal.SIGKILL)
            except ProcessLookupError:
                pass
        elif proc.poll() is None:
            proc.kill()
        proc.wait(timeout=8)
        if writer:
            writer.join(2)
        else:
            proc.stdin.close()
    if errors or writer.is_alive():
        raise OSError("Incomplete prompt delivery")
    return proc.returncode
