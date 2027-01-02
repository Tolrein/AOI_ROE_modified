from unittest import TestCase
from collections import Counter
from societies import profiles,adjust
class SocialTests(TestCase):
    def test_profiles(self):
        profiles()
    def test_protection(self):
        p,_=profiles()
        v=Counter(freemen=12,citizen=4)
        self.assertEqual(adjust(v,p['ISR'],True,True,True,True),v)
    def test_conservation(self):
        for p in profiles()[0].values():
            for n in range(1,39):
                v=Counter(freemen=n,citizen=n//2,slaves=2,tribesmen=3)
                for city in (False,True):
                    w=adjust(v,p,city,True,True,False)
                    self.assertEqual(w.total(),v.total())
                    self.assertEqual((w['slaves'],w['tribesmen']),(2,3))
                    self.assertTrue(min(w.values())>=0)
