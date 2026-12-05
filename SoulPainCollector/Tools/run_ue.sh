#!/bin/bash
# usage: Tools/run_ue.sh <script.py> <logname>
cd "$(dirname "$0")/.."
UE="/c/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe"
P="$(cygpath -m "$PWD")"
"$UE" "$P/SoulPainCollector.uproject" -run=pythonscript -script="$P/Tools/$1" -unattended -nosplash -nullrhi -stdout -FullStdOutLogOutput > "Saved/$2.log" 2>&1
echo "exit $?"
grep -a -E "Error|Warning: .*Python|LogPython|Traceback|File \"" "Saved/$2.log" | grep -a -v -i "pip-enabled\|start-up script\|aqProf\|Vtune\|WinPix\|UnifiedErrorTest\|Error with\|FError" | cut -c1-300 | tail -60
