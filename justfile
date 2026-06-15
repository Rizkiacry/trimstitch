# slice vertical image into N strips side-by-side
# usage: just slice N [input_dir] [output_dir]
# auto-detect platform for default dir
default_dir := if shell("uname -o") == "Android" { "~/storage/downloads" } else { "~/Downloads/" }

slice n input_dir=default_dir output_dir=default_dir:
    python3 scripts/trimstitch.py {{n}} {{input_dir}} {{output_dir}}
