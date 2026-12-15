cd "/d/3d shorts/freefall/render_full"; t=${1:-1097}; sleep 60
while :; do n=$(ls f*.png | wc -l); [ -f DONE.txt ] && { echo "DONE $(cat DONE.txt) frames=$n"; break; }; [ -f error.txt ] && { echo "ERROR $(tail -3 error.txt) frames=$n"; break; }; [ $n -ge $t ] && { echo "REACHED $n"; break; }
new=$(ls -t f*.png | head -1); age=$(( $(date +%s) - $(stat -c %Y "$new") )); [ $age -gt 400 ] && { echo "STALL last=$new age=$age frames=$n"; break; }; fr=$(df -m /d | tail -1 | awk '{print $4}'); [ "$fr" -lt 1500 ] && { echo "LOW DISK $fr frames=$n"; break; }; sleep 20; done
