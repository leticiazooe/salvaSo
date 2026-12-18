import time, os, unittest, tempfile
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from core import parse_hotkey, crop_box, cleanup, temp_files, new_path, validate, DEFAULTS

class CoreTests(unittest.TestCase):
    def test_hotkeys(self):
        self.assertEqual(parse_hotkey("Win+Shift+T"),(12,84))
        self.assertEqual(parse_hotkey("Ctrl+Alt+S"),(3,83))
        self.assertEqual(parse_hotkey("Windows + shift + t"),(12,84))
        for key in ("T","Shift+T","Win+Win+T","Win+A+B","Win+Unknown"):
            with self.assertRaises(ValueError): parse_hotkey(key)
    def test_region(self):
        self.assertEqual(crop_box((20,25),(2,4),100,100),(2,4,20,25))
        self.assertEqual(crop_box((-10,-20),(200,200),100,100),(0,0,100,100))
        self.assertIsNone(crop_box((2,2),(3,3),100,100))
    def test_cleanup(self):
        with tempfile.TemporaryDirectory() as folder:
            old,new=new_path(folder,"temp_"),new_path(folder,"temp_")
            other=Path(folder)/"my-photo.png"
            for p in (old,new,other): p.touch()
            now=time.time(); os.utime(old,(now-7200,now-7200)); os.utime(other,(now-7200,now-7200))
            self.assertEqual(len(temp_files(folder)),2)
            self.assertEqual(cleanup(1,folder,now),1)
            self.assertFalse(old.exists()); self.assertTrue(new.exists()); self.assertTrue(other.exists())
    def test_duplicate(self):
        with self.assertRaises(ValueError): validate({**DEFAULTS,"permanent":"Alt+Ctrl+T"})
    def test_invalid_expiration(self):
        with self.assertRaises(ValueError): validate({**DEFAULTS,"hours":0})

if __name__=="__main__": unittest.main()
