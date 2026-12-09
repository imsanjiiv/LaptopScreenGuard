"""Run: python -m unittest discover -s maintenance/tests -v"""
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
from face_store import FaceStore, authorized_present

class ProfilesTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'owner-face.npz';self.store=FaceStore(self.path)
        self.feature=np.ones((1,128),dtype=np.float32)

    def test_optional_faces_pin_limit_and_last_face(self):
        profiles=self.store.save_change('123456',self.feature,'Sanjeev')
        with self.assertRaises(ValueError):self.store.save_change('000000',self.feature,'Wrong')
        for name in ('Boss','Colleague','Guest'):
            profiles=self.store.save_change('123456',self.feature,name)
        self.assertEqual(len(profiles),4)
        with self.assertRaises(ValueError):self.store.save_change('123456',self.feature,'Fifth')
        self.store.save_change('123456',self.feature*2,'New Boss',replace_id=profiles[1][0])
        self.assertEqual(self.store.load()[0][1][1],'New Boss')
        for profile in profiles[1:]:self.store.save_change('123456',remove_id=profile[0])
        with self.assertRaises(ValueError):self.store.save_change('123456',remove_id=profiles[0][0])

    def test_old_face_migration_preserves_pin_and_embedding(self):
        salt=b'1234567890abcdef';digest=hashlib.scrypt(b'654321',salt=salt,n=16384,r=8,p=1)
        np.savez(self.path,feature=self.feature,salt=salt,digest=digest)
        self.store.save_change('654321',self.feature*2,'Boss')
        profiles,saved_salt,saved_digest=self.store.load()
        self.assertEqual(len(profiles),2)
        np.testing.assert_array_equal(profiles[0][2],self.feature)
        self.assertEqual((salt,digest),(saved_salt,saved_digest))
        with np.load(self.path,allow_pickle=False) as saved:
            np.testing.assert_array_equal(saved['feature'],self.feature)

    def test_failed_write_leaves_old_data(self):
        self.store.save_change('123456',self.feature,'Owner');original=self.path.read_bytes()
        with patch('face_store.os.replace',side_effect=OSError('Disk unavailable')):
            with self.assertRaises(OSError):self.store.save_change('123456',self.feature,'Boss')
        self.assertEqual(self.path.read_bytes(),original)

    def test_any_authorized_face_with_unknown_people(self):
        matcher=type('Matcher',(),{'match':lambda self,a,b,metric:float(a==b)})()
        profiles=[('a','Owner',10),('b','Boss',20)]
        self.assertTrue(authorized_present(matcher,[99,20],profiles,0))
        self.assertTrue(authorized_present(matcher,[10],profiles,0))
        self.assertFalse(authorized_present(matcher,[99],profiles,0))
        self.assertFalse(authorized_present(matcher,[],profiles,0))

    def test_invalid_store_and_samples_fail_closed(self):
        with self.assertRaises(ValueError):self.store.save_change('123456',np.ones((1,5)),'Bad')
        self.path.write_bytes(b'invalid')
        with self.assertRaises(Exception):self.store.load()

    def test_profile_photos_follow_add_replace_and_remove(self):
        profiles=self.store.save_change('123456',self.feature,'Full Name',photo=b'jpeg-one')
        first=profiles[0][0]
        self.assertEqual(self.store.photos(),{first:b'jpeg-one'})
        profiles=self.store.save_change('123456',self.feature,'Other Person',photo=b'jpeg-two')
        second=profiles[1][0]
        self.store.save_change('123456',self.feature,'Updated Name',replace_id=first,photo=b'jpeg-new')
        self.assertEqual(self.store.photos(),{first:b'jpeg-new',second:b'jpeg-two'})
        with self.assertRaises(ValueError):
            self.store.save_change('000000',self.feature,'Bad',replace_id=first,photo=b'invalid')
        self.store.save_change('123456',remove_id=second)
        self.assertEqual(self.store.photos(),{first:b'jpeg-new'})

if __name__=='__main__':unittest.main()
