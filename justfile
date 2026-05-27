# slice vertical image into N strips side-by-side
slice n:
    echo "{{n}}" | python3 scripts/trimstitch.py
