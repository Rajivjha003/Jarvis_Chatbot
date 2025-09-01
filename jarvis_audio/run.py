# --- OpenMP / threading guard: must be before any other imports ---
import os
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")  # allow duplicate OpenMP runtime
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

# Optional: hush that webrtcvad pkg_resources warning
import warnings
warnings.filterwarnings("ignore", category=UserWarning, module="webrtcvad")

from jarvisx.cli import main

if __name__ == "__main__":
    main()
