"""
R Executor - Handles R script execution via subprocess
"""

import subprocess
import uuid
import platform
from datetime import datetime
from pathlib import Path
from typing import Tuple, Optional
from dataclasses import dataclass
import glob

from config.settings import R_EXECUTABLE, R_TIMEOUT, R_SCRIPTS_DIR, R_COMMON_PATHS_WINDOWS


@dataclass
class ExecutionResult:
    """Result of R script execution"""
    success: bool
    output_path: str
    stdout: str
    stderr: str
    execution_time: float
    error_message: Optional[str] = None


class RExecutor:
    """
    Executes R scripts safely via subprocess.

    Features:
    - Auto-detect R installation
    - Execute R scripts with timeout
    - Generate unique filenames
    - Inject data and output paths into R code
    - Comprehensive error handling
    """

    def __init__(self, r_executable: str = R_EXECUTABLE, timeout: int = R_TIMEOUT):
        self.r_executable = r_executable
        self.timeout = timeout
        self.r_scripts_dir = Path(R_SCRIPTS_DIR)

    def find_r_path(self) -> Optional[str]:
        """
        Auto-detect R installation path.

        Strategy:
        1. Try 'Rscript' command (if in PATH)
        2. Check common Windows locations
        3. Return None if not found

        Returns:
            str: Path to Rscript executable, or None if not found
        """
        # Try default Rscript command
        if self.check_r_installation("Rscript"):
            return "Rscript"

        # Platform-specific search
        if platform.system() == "Windows":
            return self._find_r_windows()

        return None

    def _find_r_windows(self) -> Optional[str]:
        """
        Search for R in common Windows locations.

        Returns:
            str: Path to Rscript.exe, or None if not found
        """
        for pattern in R_COMMON_PATHS_WINDOWS:
            matches = glob.glob(pattern)
            if matches:
                # Get the latest version (sorted)
                latest = sorted(matches, reverse=True)[0]
                if self.check_r_installation(latest):
                    return latest

        return None

    def check_r_installation(self, r_path: str = None) -> bool:
        """
        Check if R is installed and accessible.

        Args:
            r_path: Path to Rscript executable (optional)

        Returns:
            bool: True if R is accessible, False otherwise
        """
        r_cmd = r_path or self.r_executable

        try:
            result = subprocess.run(
                [r_cmd, "--version"],
                capture_output=True,
                text=True,
                timeout=10
            )
            return result.returncode == 0
        except (FileNotFoundError, subprocess.TimeoutExpired, Exception):
            return False

    def get_r_version(self, r_path: str = None) -> str:
        """
        Get R version string.

        Args:
            r_path: Path to Rscript executable (optional)

        Returns:
            str: R version or error message
        """
        r_cmd = r_path or self.r_executable

        try:
            result = subprocess.run(
                [r_cmd, "--version"],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode == 0:
                # Parse version from output
                lines = result.stdout.split("\n")
                if lines:
                    return lines[0]
            return "Unknown version"
        except Exception as e:
            return f"Error: {str(e)}"

    def execute(self, r_code: str, data_path: str, output_path: str) -> ExecutionResult:
        """
        Execute R code via subprocess.

        Args:
            r_code: R code template
            data_path: Path to input CSV file
            output_path: Path to save output chart

        Returns:
            ExecutionResult: Execution result with status and outputs
        """
        # Generate unique script ID
        script_id = self._generate_unique_id()
        script_path = self.r_scripts_dir / f"script_{script_id}.R"

        # Inject paths into R code
        full_code = self._inject_paths(r_code, data_path, output_path)

        # Write script file
        try:
            script_path.write_text(full_code, encoding="utf-8")
        except Exception as e:
            return ExecutionResult(
                success=False,
                output_path="",
                stdout="",
                stderr=str(e),
                execution_time=0,
                error_message=f"Failed to write R script: {str(e)}"
            )

        # Execute script
        try:
            start_time = datetime.now()
            result = subprocess.run(
                [self.r_executable, str(script_path)],
                capture_output=True,
                text=True,
                timeout=self.timeout,
                cwd=str(self.r_scripts_dir)
            )
            execution_time = (datetime.now() - start_time).total_seconds()

            # Check if output file was created
            output_exists = Path(output_path).exists()

            return ExecutionResult(
                success=(result.returncode == 0 and output_exists),
                output_path=output_path if output_exists else "",
                stdout=result.stdout,
                stderr=result.stderr,
                execution_time=execution_time,
                error_message=result.stderr if result.returncode != 0 else None
            )

        except subprocess.TimeoutExpired:
            return ExecutionResult(
                success=False,
                output_path="",
                stdout="",
                stderr="",
                execution_time=self.timeout,
                error_message=f"R script timed out after {self.timeout} seconds"
            )
        except Exception as e:
            return ExecutionResult(
                success=False,
                output_path="",
                stdout="",
                stderr=str(e),
                execution_time=0,
                error_message=f"Unexpected error: {str(e)}"
            )

    def _generate_unique_id(self) -> str:
        """
        Generate unique ID using timestamp + UUID.

        Returns:
            str: Unique ID (e.g., "20241210_143052_123456_a1b2c3d4")
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        unique = uuid.uuid4().hex[:8]
        return f"{timestamp}_{unique}"

    def _inject_paths(self, r_code: str, data_path: str, output_path: str) -> str:
        """
        Inject data and output paths into R code.

        Args:
            r_code: R code template
            data_path: Path to input data
            output_path: Path to output chart

        Returns:
            str: Complete R code with paths
        """
        # Convert Windows paths to R-compatible format
        data_path = data_path.replace("\\", "/")
        output_path = output_path.replace("\\", "/")

        header = f'''
# ============================================
# AUTO-GENERATED HEADER
# ============================================
DATA_PATH <- "{data_path}"
OUTPUT_PATH <- "{output_path}"

# Load data
data <- read.csv(DATA_PATH, stringsAsFactors = FALSE)

'''

        footer = f'''

# ============================================
# AUTO-GENERATED FOOTER
# ============================================
# Save plot
ggsave(OUTPUT_PATH, plot = last_plot(), width = 10, height = 6, dpi = 150)
'''

        return header + r_code + footer
