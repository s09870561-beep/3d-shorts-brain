cd "/d/3d shorts/_temp/dragon"; end=$(date -d '22:34:50' +%s); while [ $(date +%s) -lt $end ]; do python ../../dragon/scripts/post.py fast1 fast1_post --inc; sleep 15; done
