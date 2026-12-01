#!/bin/sh
# Replace the application code inside a released AppImage, keeping its runtime, Python,
# LibreOffice, FFmpeg and models exactly as they were.
#   packaging/refresh_appimage.sh OLD.AppImage NEW.AppImage [work-dir]
# Works for x86_64 and arm64 files on any Linux host (the AppImage is never executed).
set -eu
OLD=$1; NEW=$2; WORK=${3:-$(mktemp -d)}
SRC=$(cd "$(dirname "$0")/.." && pwd)
# The squashfs starts right after the runtime ELF: end of its section header table.
OFFSET=$(python3 - "$OLD" <<'EOF'
import struct,sys
with open(sys.argv[1],'rb') as f:
    head=f.read(64);shoff,=struct.unpack_from('<Q',head,0x28);size,count=struct.unpack_from('<HH',head,0x3A)
    end=shoff+size*count;f.seek(end);assert f.read(4)==b'hsqs','no squashfs after the runtime'
print(end)
EOF
)
mkdir -p "$WORK"
head -c "$OFFSET" "$OLD" > "$WORK/runtime"
unsquashfs -q -n -o "$OFFSET" -d "$WORK/root" "$OLD"
rm -rf "$WORK/root/app/donusturucu"
cp -r "$SRC/donusturucu" "$WORK/root/app/donusturucu"
find "$WORK/root/app/donusturucu" -name __pycache__ -prune -exec rm -rf {} +
chmod -R a+rX "$WORK/root/app/donusturucu"
mksquashfs "$WORK/root" "$WORK/app.squashfs" -root-owned -noappend -comp zstd -quiet
cat "$WORK/runtime" "$WORK/app.squashfs" > "$NEW"
chmod +x "$NEW"
echo "$NEW: runtime $OFFSET bytes + $(stat -c %s "$WORK/app.squashfs") bytes squashfs"
