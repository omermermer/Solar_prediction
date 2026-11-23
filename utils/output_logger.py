import atexit
import sys
from pathlib import Path


class Tee:
    def __init__(self, *streams):
        self.streams = streams

    def write(self, data):
        for stream in self.streams:
            try:
                stream.write(data)
            except UnicodeEncodeError:
                encoding = getattr(stream, "encoding", None) or "utf-8"
                safe_data = data.encode(encoding, errors="replace").decode(encoding)
                stream.write(safe_data)
            stream.flush()

    def flush(self):
        for stream in self.streams:
            stream.flush()

    def isatty(self):
        return False


class OutputLogger:
    def __init__(self, filename="output.txt"):
        self.base_dir = Path.cwd()
        self.log_path = self.base_dir / filename
        self.original_stdout = sys.stdout
        self.original_stderr = sys.stderr
        self.log_file = open(self.log_path, "w", encoding="utf-8")
        self._closed = False
        sys.stdout = Tee(self.original_stdout, self.log_file)
        sys.stderr = Tee(self.original_stderr, self.log_file)
        atexit.register(self.stop)
        print(f"Console output is being saved to: {self.log_path}")

    def stop(self):
        if self._closed:
            return
        sys.stdout = self.original_stdout
        sys.stderr = self.original_stderr
        try:
            self.log_file.flush()
        finally:
            self.log_file.close()
            self._closed = True
