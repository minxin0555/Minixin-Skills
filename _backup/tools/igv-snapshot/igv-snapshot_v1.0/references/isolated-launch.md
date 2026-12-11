# Launching IGV: isolated, port-free batch runs

> [!NOTE]
> The launcher below is assembled from a setup that was debugged on a Linux multi-user server with IGV 2.19 (bundled JDK) and an existing `Xvnc`. The script as written has not been executed verbatim in every environment; if it fails, read the log, fix the obvious path/flag issue, or move down the method ladder.

## 1. Why isolation

- IGV normally reads/writes `~/igv/` (prefs, genomes cache) and `~/.igv/java_arguments`, and listens on port **60151**. On shared servers, or when the user already has IGV open, a batch run can clobber their settings or fail to bind the port.
- Isolation recipe:
  - Run IGV's **bundled** `jdk*/bin/java` directly with module `org.igv/org.broad.igv.ui.Main` — this bypasses `igv.sh`, so `~/.igv/java_arguments` is not read.
  - Pass **both** `-Duser.home="$TMP_HOME"` and `--igvDirectory "$TMP_IGV_DIR"`.
  - **Copy the prepared `prefs.properties` into `$TMP_IGV_DIR/prefs.properties` before launch.** IGV reads this file while creating its main window; only then do `IGV.Bounds` and `PORT_ENABLED` take effect.
  - `PORT_ENABLED=false` in that file: no port conflict with anyone, so several isolated runs can execute in parallel (e.g. put an extreme-depth locus in its own run).
- Headless Linux display: **`Xvnc` without any port**, instead of installing `xvfb-run`:
  - `-displayfd 3` lets the server pick a free display number and write it to fd 3.
  - `-nolisten tcp -rfbport -1` opens no X11 TCP port and no VNC port.
  - `-geometry 3840x2400 -depth 24` gives a canvas larger than `IGV.Bounds` (`2200x1100`). The bounds must be **strictly smaller** than the geometry, otherwise IGV silently falls back to its default ~1150 px width.
  - Clean up the Xvnc process and temp directories with `trap`.

## 2. Locate the IGV pieces

An IGV 2.19 Linux/macOS distribution contains `igv.sh`, `igv.args`, `lib/` (module path) and a bundled `jdk-*/`.

```bash
# Linux zip install
ls -d /path/to/IGV_Linux_2.19.*/jdk*/bin/java /path/to/IGV_Linux_2.19.*/igv.args
# macOS app bundle (layout differs between releases; search for it)
find /Applications/IGV*.app -name igv.args -o -path '*bin/java' -type f
# Confirm the main module/class used by this release
grep -o -- '--module=[^ "]*' /path/to/IGV/igv.sh
```

`IGV_HOME` below = the directory containing `igv.args` and `lib/`. If the bundled JDK lives elsewhere, set `JAVA=/abs/path/to/bin/java`.

## 3. Launcher script (methods 1 and 2a)

Save as `run_igv_isolated.sh`, `chmod +x`, then:

```bash
./run_igv_isolated.sh /abs/IGV_HOME /abs/out/prefs.properties /abs/out/batch.igv
```

```bash
#!/usr/bin/env bash
# Isolated, port-free IGV batch run.
#   Linux:  Xvnc (port-free) if available, else xvfb-run.
#   macOS:  no virtual display; same home/igvDirectory/prefs isolation.
# Env overrides: JAVA, XMX (default 8g), GEOMETRY (default 3840x2400), LOG.
set -euo pipefail

IGV_HOME=${1:?usage: run_igv_isolated.sh IGV_HOME PREFS BATCH}
PREFS=${2:?prefs.properties path}
BATCH=${3:?batch .igv path}
GEOMETRY=${GEOMETRY:-3840x2400}
XMX=${XMX:-8g}
LOG=${LOG:-"$(cd "$(dirname "$BATCH")" && pwd)/igv_run.log"}

# Bundled JDK first; system java only as a fallback (needs a Java version supported by this IGV release).
if [ -z "${JAVA:-}" ]; then
  JAVA=$(ls -d "$IGV_HOME"/jdk*/bin/java "$IGV_HOME"/../jdk*/bin/java 2>/dev/null | head -n1 || true)
  [ -n "$JAVA" ] || JAVA=$(command -v java)
fi

TMP_ROOT=$(mktemp -d "${TMPDIR:-/tmp}/igv_iso.XXXXXX")
TMP_HOME="$TMP_ROOT/home"
TMP_IGV_DIR="$TMP_ROOT/igv"
mkdir -p "$TMP_HOME" "$TMP_IGV_DIR"
cp "$PREFS" "$TMP_IGV_DIR/prefs.properties"   # must exist BEFORE IGV starts

XVNC_PID=""
cleanup() {
  if [ -n "$XVNC_PID" ]; then kill "$XVNC_PID" 2>/dev/null || true; fi
  rm -rf "$TMP_ROOT"
}
trap cleanup EXIT INT TERM

JAVA_CMD=("$JAVA" "-Xmx$XMX" "--module-path=$IGV_HOME/lib")
[ -f "$IGV_HOME/igv.args" ] && JAVA_CMD+=("@$IGV_HOME/igv.args")
JAVA_CMD+=(
  "-Duser.home=$TMP_HOME"
  "-Djava.net.preferIPv4Stack=true"
  "--module=org.igv/org.broad.igv.ui.Main"
  "--igvDirectory" "$TMP_IGV_DIR"
  "-b" "$BATCH"
)

WRAP=()
if [ "$(uname -s)" = "Linux" ]; then
  if command -v Xvnc >/dev/null 2>&1; then
    DISP_FILE="$TMP_ROOT/display"
    Xvnc -displayfd 3 -nolisten tcp -rfbport -1 -SecurityTypes None \
         -geometry "$GEOMETRY" -depth 24 \
         3>"$DISP_FILE" >"$TMP_ROOT/xvnc.log" 2>&1 &
    XVNC_PID=$!
    for _ in $(seq 1 100); do [ -s "$DISP_FILE" ] && break; sleep 0.1; done
    if [ ! -s "$DISP_FILE" ]; then
      echo "Xvnc did not report a display number" >&2
      cat "$TMP_ROOT/xvnc.log" >&2
      exit 1
    fi
    export DISPLAY=":$(tr -d '[:space:]' < "$DISP_FILE")"
  elif command -v xvfb-run >/dev/null 2>&1; then
    WRAP=(xvfb-run --auto-servernum --server-args="-screen 0 ${GEOMETRY}x24")
  else
    echo "No Xvnc or xvfb-run found; set DISPLAY to an existing X server or install one." >&2
    [ -n "${DISPLAY:-}" ] || exit 1
  fi
fi

echo "IGV run: java=$JAVA display=${DISPLAY:-none} igvDirectory=$TMP_IGV_DIR log=$LOG"
# ${WRAP[@]+...} keeps an empty array safe under `set -u` on bash 3.2 (macOS)
${WRAP[@]+"${WRAP[@]}"} "${JAVA_CMD[@]}" >"$LOG" 2>&1
```

Notes:
- If IGV hangs (e.g. an unexpected modal dialog, or a pathological locus), wrap the final command in `timeout <seconds>` and inspect `igv_run.log`.
- For parallel runs, split the locus list into several batch scripts (each with its own `snapshotDirectory` filenames and `saveSession` path) and start one launcher per script; each gets its own Xvnc and igvDirectory.
- If the genome is an IGV-hosted ID (e.g. `hg38`), the isolated igvDirectory has an empty genome cache, so it will be downloaded on every run; prefer a local indexed FASTA, or point `--igvDirectory` at a persistent private directory instead of a temp one.

## 4. Simpler fallback (method 2b): the `igv.sh` wrapper

Use when the direct `java` launch cannot be made to work (unusual install layout, module name mismatch).

```bash
mkdir -p /abs/tmp_igv_dir && cp /abs/out/prefs.properties /abs/tmp_igv_dir/prefs.properties
# Desktop
/abs/IGV_HOME/igv.sh --igvDirectory /abs/tmp_igv_dir -b /abs/out/batch.igv
# Headless Linux
xvfb-run --auto-servernum --server-args="-screen 0 3840x2400x24" \
    /abs/IGV_HOME/igv.sh --igvDirectory /abs/tmp_igv_dir -b /abs/out/batch.igv
```

Caveats: `igv.sh` reads `~/.igv/java_arguments` (user heap/JVM flags) and `user.home` is not isolated. If `--igvDirectory` is rejected by an old release, drop it and accept that the user's `~/igv/prefs.properties` is used; then set the important view preferences in the batch script with `preference` commands (bounds and port settings cannot be set that way).
