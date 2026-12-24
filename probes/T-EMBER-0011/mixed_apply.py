import pathlib, sys
HERE=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
sys.argv.append("--apply")
import mixed_repair
mixed_repair.main()
