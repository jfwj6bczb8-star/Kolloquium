#!/bin/bash
set -euo pipefail

GUI_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(cd "$GUI_DIR/.." && pwd)"
BA_CODE_ROOT="$(cd "$PROJECT_ROOT/.." && pwd)"
GUI_SCRIPT="$GUI_DIR/testing_ui.py"

if [ -x /opt/anaconda3/bin/python3 ]; then
  PYTHON_BIN="/opt/anaconda3/bin/python3"
else
  PYTHON_BIN="$(command -v python3)"
fi

if [ -x /opt/homebrew/opt/openjdk/bin/java ]; then
  export JAVA_HOME="/opt/homebrew/opt/openjdk/libexec/openjdk.jdk/Contents/Home"
  export PATH="/opt/homebrew/opt/openjdk/bin:$PATH"
fi

TMP_GUI_DIR="/tmp/ba_code_gui"
mkdir -p "$TMP_GUI_DIR"
TMP_GUI_SCRIPT="$TMP_GUI_DIR/testing_ui.py"
cp "$GUI_SCRIPT" "$TMP_GUI_SCRIPT"

export WFCLUST_PYTHON_BIN="$PYTHON_BIN"
export WFCLUST_GUI_SOURCE_SCRIPT="$GUI_SCRIPT"
export WFCLUST_ME_ROOT="$PROJECT_ROOT"
export WFCLUST_ME_GUROBI_JAR="$BA_CODE_ROOT/lib/gurobi.jar"
export WFCLUST_ME_EXTRA_CLASSPATH="$BA_CODE_ROOT/lib/gson.jar"
export WFCLUST_SUITE_DATA_ROOT="$PROJECT_ROOT/Datensatz"
export WFCLUST_UI_DEFAULT_PROJECT="me"

"$PYTHON_BIN" "$TMP_GUI_SCRIPT" \
  --me-root "$PROJECT_ROOT" \
  --tools-root "$GUI_DIR" \
  --default-project me

status=$?
if [ $status -ne 0 ]; then
  echo
  echo "GUI wurde mit Fehlercode $status beendet."
  read -n 1 -s -r -p "Taste drücken zum Schließen..."
  echo
fi

exit $status
