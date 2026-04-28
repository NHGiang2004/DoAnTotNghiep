"""
Giao diện dòng lệnh (CLI) cho công cụ Tự động sinh Unit Test.
Quản lý luồng công việc từ tiếp nhận tham số, quét tệp tin, kích hoạt generator 
đến thực thi kiểm thử và hiển thị tổng hợp báo cáo kết quả trên Terminal.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from typing import Any, Dict, List

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.progress import Progress
    from rich.table import Table

    HAS_RICH = True
except ImportError:
    HAS_RICH = False

from .code_generator import generate_test_file

console = Console() if HAS_RICH else None


def _print_rich_summary(summary: Dict[str, Any], dry_run: bool) -> None:
    """
    Hiển thị bảng tổng kết kết quả sau khi quá trình sinh test kết thúc.
    Hỗ trợ hiển thị giao diện Rich đẹp mắt nếu thư viện có sẵn.
    """
    if not HAS_RICH:
        print("\n--- Auto Test Generator Summary ---")
        for k, v in summary.items():
            print(f"{k.replace('_', ' ').capitalize():<24}: {v}")
        print("-----------------------------------")
        return

    table = Table(title="[bold blue]Auto Test Generator Summary[/bold blue]")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="magenta", justify="right")

    table.add_row("Scanned files", str(summary["files"]))
    table.add_row("Supported functions", str(summary["supported_functions"]))
    table.add_row("Skipped functions", str(summary["skipped_functions"]))
    table.add_row("Generated test cases", str(summary["generated_tests"]))
    if not dry_run:
        table.add_row("Generated test files", str(summary["generated_files"]))
    table.add_row("Syntax-error files", str(summary["syntax_errors"]))

    console.print(table)


def _collect_python_files(path: str) -> List[str]:
    """
    Thu thập danh sách các tệp tin .py từ đường dẫn đầu vào.
    Hỗ trợ cả tệp đơn lẻ và quét tệp trong thư mục.
    """
    if os.path.isfile(path):
        return [path] if path.endswith(".py") else []
    if os.path.isdir(path):
        files = [
            os.path.join(path, name)
            for name in os.listdir(path)
            if name.endswith(".py") and not name.startswith("__")
        ]
        return sorted(files)
    return []


def main() -> None:
    """
    Hàm entry point của công cụ. Thiết lập các tham số dòng lệnh (CLI arguments)
    và điều phối toàn bộ chu trình xử lý tệp tin.
    """
    parser = argparse.ArgumentParser(
        description="Auto Test Generator - AST-based Static Analysis Tool"
    )
    parser.add_argument("input", help="A Python file or a directory of Python files.")
    parser.add_argument(
        "--out",
        "-o",
        default="tests_output",
        help="Directory where generated pytest files will be written.",
    )
    parser.add_argument(
        "--module",
        "-m",
        help="Optional import prefix (e.g., package name).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Parse files and print extracted metadata without writing files.",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Print per-file processing details.",
    )
    parser.add_argument(
        "--run",
        action="store_true",
        help="Run pytest immediately after generation.",
    )
    
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"Error: path does not exist -> {args.input}")
        sys.exit(1)

    files = _collect_python_files(args.input)
    if not files:
        print("Error: no eligible Python files were found.")
        sys.exit(1)

    summary = {
        "files": len(files),
        "generated_files": 0,
        "syntax_errors": 0,
        "supported_functions": 0,
        "skipped_functions": 0,
        "generated_tests": 0,
    }

    if not args.dry_run:
        if os.path.exists(args.out):
            # Xóa các file cũ để tránh xung đột khi đổi thư mục đầu vào
            for junk in os.listdir(args.out):
                junk_path = os.path.join(args.out, junk)
                try:
                    if os.path.isfile(junk_path):
                        os.remove(junk_path)
                    elif os.path.isdir(junk_path) and junk != "__pycache__":
                        import shutil
                        shutil.rmtree(junk_path)
                except Exception:
                    pass
        else:
            os.makedirs(args.out, exist_ok=True)

    if HAS_RICH and not args.dry_run:
        with Progress() as progress:
            task = progress.add_task("[green]Generating tests...", total=len(files))
            for file_path in files:
                result = generate_test_file(
                    file_path,
                    args.out,
                    module_path=args.module,
                    dry_run=args.dry_run,
                )
                _update_summary(summary, result, args.verbose)
                progress.update(task, advance=1)
    else:
        for file_path in files:
            if args.verbose:
                mode = "DRY-RUN" if args.dry_run else "GENERATE"
                print(f"[{mode}] {file_path}")

            result = generate_test_file(
                file_path,
                args.out,
                module_path=args.module,
                dry_run=args.dry_run,
            )
            _update_summary(summary, result, args.verbose)
            if args.dry_run:
                _print_dry_run_details(result)

    _print_rich_summary(summary, args.dry_run)

    if args.run and not args.dry_run:
        _run_pytest(args.out, args.module, args.input)


def _update_summary(summary: Dict[str, Any], result: Dict[str, Any], verbose: bool) -> None:
    functions = result.get("functions", [])
    skipped_functions = result.get("skipped_functions", [])
    summary["supported_functions"] += max(0, len(functions) - len(skipped_functions))
    summary["skipped_functions"] += len(skipped_functions)
    summary["generated_tests"] += result.get("generated_tests", 0)

    if result["status"] == "syntax_error":
        summary["syntax_errors"] += 1
        return

    if result["status"] == "generated":
        summary["generated_files"] += 1


def _print_dry_run_details(result: Dict[str, Any]) -> None:
    functions = result.get("functions", [])
    for func in functions:
        name_str = f"{func['name']}({', '.join(a['name'] for a in func['args'])}) -> {func['return_type']}"
        if func.get("is_async"):
            name_str = f"async {name_str}"
        print(f"  - {name_str}")
        if func.get("unsupported_reason"):
            print(f"      unsupported: {func['unsupported_reason']}")
        else:
            print(f"      branches: {func.get('branches', [])}")
            print(
                f"      raises: {func.get('raises', False)} / unconditional_raise: {func.get('unconditional_raise', False)}"
            )


def _run_pytest(test_dir: str, module_path: str | None, input_path: str) -> None:
    """
    Thực thi Pytest trên thư mục chứa code test vừa được sinh ra.
    Hiển thị kết quả trực tiếp trên Terminal kèm theo báo cáo độ bao phủ mã nguồn.
    """
    if HAS_RICH:
        console.print(Panel(f"[bold green]Running pytest on {test_dir}...[/bold green]"))
    else:
        print(f"\nRunning pytest on {test_dir}...")

    cmd = [
        sys.executable,
        "-m",
        "pytest",
        test_dir,
        "-v",
        "-p",
        "no:html",
        "-p",
        "no:jsonreport",
    ]

    if module_path:
        cmd.extend([f"--cov={module_path}", "--cov-report=term-missing"])

    # Cấu hình PYTHONPATH để pytest có thể tìm thấy mã nguồn gốc
    env = os.environ.copy()
    current_pp = env.get("PYTHONPATH", "")
    additional_path = os.path.abspath(input_path if os.path.isdir(input_path) else os.path.dirname(input_path))
    env["PYTHONPATH"] = f"{additional_path}{os.pathsep}{current_pp}" if current_pp else additional_path

    try:
        subprocess.run(cmd, check=False, env=env)
    except Exception as e:
        if HAS_RICH:
            console.print(f"[bold red]Error during test execution:[/bold red] {e}")
        else:
            print(f"Error during test execution: {e}")

if __name__ == "__main__":
    main()
