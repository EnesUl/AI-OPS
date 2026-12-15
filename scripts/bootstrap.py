# aiops-motoru/scripts/bootstrap.py
#
# Adım: 1.1  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Geliştirme makinesinin hazır olup olmadığını kontrol eder; Linux, Windows ve macOS'ta aynı şekilde çalışır.
#
# Nasıl çalışır:
#   - Bash yerine Python ile yazılır ki her işletim sisteminde çalışsın (python scripts/bootstrap.py).
#   - Kontroller: Python 3.12, docker ve docker compose komutları, Docker'ın çalışıyor olması, boş disk (en az 20 GB) ve RAM (dil modeli API ile 8 GB, yerel modelle 16 GB).
#   - İşletim sistemi yalnızca bilgi olarak yazdırılır; hiçbir kontrol belirli bir dağıtıma bağlı değildir.
#   - .env yoksa .env.example'dan kopyalanır.
#
# İlişkili dosyalar:
#   - .env.example
#   - Makefile

from __future__ import annotations

import argparse
import platform
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

MIN_PYTHON = (3, 12)
MIN_DISK_GB = 20
MIN_RAM_GB_API = 8  # dil modeli bir API üzerinden kullanılıyorsa
MIN_RAM_GB_LOCAL = 16  # dil modeli yerelde çalışacaksa
DOCKER_TIMEOUT_SEC = 20

GIB = 1024**3
ROOT = Path(__file__).resolve().parent.parent

OK = "OK"
WARN = "UYARI"
FAIL = "HATA"


@dataclass
class CheckResult:
    """Tek bir kontrolün sonucu."""

    name: str
    status: str
    detail: str
    hint: str = ""


def _run(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    """Komutu kabuk kullanmadan çalıştırır; her işletim sisteminde aynı davranır."""
    return subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=DOCKER_TIMEOUT_SEC,
        check=False,
    )


def _first_line(text: str) -> str:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return lines[0] if lines else ""


# --------------------------------------------------------------------------- #
# Kontroller
# --------------------------------------------------------------------------- #


def check_python() -> CheckResult:
    current = sys.version_info[:3]
    label = ".".join(str(part) for part in current)
    needed = ".".join(str(part) for part in MIN_PYTHON)
    if current >= MIN_PYTHON:
        return CheckResult("Python", OK, f"{label} (en az {needed} gerekli)")
    return CheckResult(
        "Python",
        FAIL,
        f"{label} bulundu, en az {needed} gerekli",
        f"Python {needed} kurun (https://www.python.org/downloads/). "
        "Servisler konteynerde zaten 3.12 ile çalışır; bu yalnızca yerel testler içindir.",
    )


def check_docker_cli() -> CheckResult:
    path = shutil.which("docker")
    if path is None:
        return CheckResult(
            "docker komutu",
            FAIL,
            "docker bulunamadı",
            "Linux'ta Docker Engine, Windows ve macOS'ta Docker Desktop kurun.",
        )
    try:
        proc = _run(["docker", "--version"])
    except (OSError, subprocess.SubprocessError) as exc:
        return CheckResult("docker komutu", FAIL, f"docker çalıştırılamadı: {exc}")
    version = _first_line(proc.stdout) or path
    return CheckResult("docker komutu", OK, version)


def check_docker_compose() -> CheckResult:
    if shutil.which("docker") is None:
        return CheckResult(
            "docker compose",
            FAIL,
            "docker olmadığı için kontrol edilemedi",
            "Önce docker kurulumunu tamamlayın.",
        )
    try:
        proc = _run(["docker", "compose", "version"])
    except (OSError, subprocess.SubprocessError) as exc:
        return CheckResult("docker compose", FAIL, f"çalıştırılamadı: {exc}")
    if proc.returncode != 0:
        return CheckResult(
            "docker compose",
            FAIL,
            "'docker compose' komutu yok",
            "Linux'ta Docker Compose eklentisini kurun (docker-compose-plugin); "
            "Docker Desktop'ta zaten gelir.",
        )
    return CheckResult("docker compose", OK, _first_line(proc.stdout))


def check_docker_daemon() -> CheckResult:
    if shutil.which("docker") is None:
        return CheckResult(
            "Docker çalışıyor mu",
            FAIL,
            "docker olmadığı için kontrol edilemedi",
        )
    try:
        proc = _run(["docker", "info", "--format", "{{.ServerVersion}}"])
    except subprocess.TimeoutExpired:
        return CheckResult(
            "Docker çalışıyor mu",
            FAIL,
            f"{DOCKER_TIMEOUT_SEC} saniyede yanıt gelmedi",
            "Docker Desktop'ın tamamen açıldığından emin olun.",
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return CheckResult("Docker çalışıyor mu", FAIL, f"çalıştırılamadı: {exc}")
    if proc.returncode != 0:
        reason = _first_line(proc.stderr) or "bilinmeyen hata"
        return CheckResult(
            "Docker çalışıyor mu",
            FAIL,
            f"Docker sunucusuna ulaşılamıyor ({reason})",
            "Linux'ta 'sudo systemctl start docker' ve kullanıcıyı docker grubuna ekleyin; "
            "Windows ve macOS'ta Docker Desktop'ı başlatın.",
        )
    return CheckResult("Docker çalışıyor mu", OK, f"sunucu sürümü {_first_line(proc.stdout)}")


def check_disk() -> CheckResult:
    free_gb = shutil.disk_usage(ROOT).free / GIB
    detail = f"{free_gb:.1f} GB boş (en az {MIN_DISK_GB} GB gerekli)"
    if free_gb >= MIN_DISK_GB:
        return CheckResult("Boş disk", OK, detail)
    return CheckResult(
        "Boş disk",
        FAIL,
        detail,
        "Docker imajları ve veritabanı için yer açın.",
    )


def total_ram_bytes() -> int | None:
    """Toplam fiziksel RAM'i okur; ek paket gerektirmez. Okunamazsa None döner."""
    system = platform.system()
    try:
        if system == "Linux":
            with open("/proc/meminfo", encoding="ascii") as handle:
                for line in handle:
                    if line.startswith("MemTotal:"):
                        return int(line.split()[1]) * 1024  # kB -> bayt
        elif system == "Darwin":
            proc = _run(["sysctl", "-n", "hw.memsize"])
            if proc.returncode == 0:
                return int(proc.stdout.strip())
        elif system == "Windows":
            import ctypes

            class MemoryStatusEx(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_ulong),
                    ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
                ]

            status = MemoryStatusEx()
            status.dwLength = ctypes.sizeof(MemoryStatusEx)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):  # type: ignore[attr-defined]
                return int(status.ullTotalPhys)
    except (OSError, ValueError, IndexError, subprocess.SubprocessError):
        return None
    return None


def check_ram(local_model: bool) -> CheckResult:
    needed_gb = MIN_RAM_GB_LOCAL if local_model else MIN_RAM_GB_API
    mode = "yerel dil modeli" if local_model else "API ile dil modeli"
    total = total_ram_bytes()
    if total is None:
        return CheckResult(
            "RAM",
            WARN,
            "toplam RAM okunamadı",
            f"{mode} için en az {needed_gb} GB RAM gerekir; elle kontrol edin.",
        )
    total_gb = total / GIB
    detail = f"{total_gb:.1f} GB ({mode} için en az {needed_gb} GB gerekli)"
    # Bazı sistemler fiziksel RAM'in küçük bir kısmını donanıma ayırır; 0.5 GB pay bırakılır.
    if total_gb + 0.5 >= needed_gb:
        return CheckResult("RAM", OK, detail)
    return CheckResult(
        "RAM",
        FAIL,
        detail,
        "Daha az RAM ile servisler yavaşlayabilir; "
        "yerel model yerine API'li dil modelini düşünün (--local-model vermeyin).",
    )


def ensure_env_file() -> CheckResult:
    env_path = ROOT / ".env"
    template = ROOT / ".env.example"
    if env_path.exists():
        return CheckResult(".env dosyası", OK, "zaten var, dokunulmadı")
    if not template.exists():
        return CheckResult(
            ".env dosyası",
            FAIL,
            ".env yok ve .env.example da bulunamadı",
            ".env.example dosyasını depodan geri yükleyin.",
        )
    shutil.copyfile(template, env_path)
    return CheckResult(
        ".env dosyası",
        OK,
        ".env.example'dan oluşturuldu",
        "Gerçek anahtarları (LLM_API_KEY, SLACK_*, GITHUB_*) .env içine yazın; bu dosyayı asla commitlemeyin.",
    )


def check_make() -> CheckResult:
    """make isteğe bağlıdır; yoksa README'deki komutlar kullanılır."""
    if shutil.which("make"):
        return CheckResult("make", OK, "bulundu")
    return CheckResult(
        "make",
        WARN,
        "bulunamadı (isteğe bağlı)",
        "README'deki docker compose komutlarını doğrudan kullanabilirsiniz.",
    )


# --------------------------------------------------------------------------- #
# Çıktı ve giriş noktası
# --------------------------------------------------------------------------- #


def print_system_info() -> None:
    """İşletim sistemi yalnızca bilgi içindir; hiçbir kontrol buna bağlı değildir."""
    print("Sistem bilgisi")
    print(f"  İşletim sistemi : {platform.system()} {platform.release()}")
    print(f"  Mimari          : {platform.machine()}")
    print(f"  Python          : {platform.python_version()} ({sys.executable})")
    print(f"  Proje klasörü   : {ROOT}")
    print()


def print_result(result: CheckResult) -> None:
    print(f"[{result.status:<6}] {result.name}: {result.detail}")
    if result.hint and result.status != OK:
        print(f"           -> {result.hint}")
    elif result.hint:
        print(f"           {result.hint}")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="AIOps motoru için geliştirme makinesi kontrolü.",
    )
    parser.add_argument(
        "--local-model",
        action="store_true",
        help=f"dil modeli yerelde çalışacaksa RAM eşiğini {MIN_RAM_GB_LOCAL} GB yapar "
        f"(varsayılan {MIN_RAM_GB_API} GB, API ile).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    # Windows konsollarında Türkçe karakterler hata vermesin.
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            reconfigure(encoding="utf-8", errors="replace")

    args = parse_args(argv)
    print_system_info()

    python_result = check_python()
    results = [
        python_result,
        check_docker_cli(),
        check_docker_compose(),
        check_docker_daemon(),
        check_disk(),
        check_ram(args.local_model),
        ensure_env_file(),
        check_make(),
    ]

    print("Kontroller")
    for result in results:
        print_result(result)
    print()

    failed = [r for r in results if r.status == FAIL]
    warned = [r for r in results if r.status == WARN]
    if failed:
        names = ", ".join(r.name for r in failed)
        print(f"Hazır değil: {len(failed)} kontrol başarısız ({names}).")
        return 1
    if warned:
        print(f"Hazır: {len(warned)} uyarı var, yukarıya bakın.")
    else:
        print("Hazır: tüm kontroller geçti.")
    print("Sonraki adım: docker compose up -d --build   (veya: make up)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
