import unittest
from datetime import datetime
from unittest.mock import patch

from reviewed import arrivals, compare


class ReviewedTests(unittest.TestCase):
    def test_manual_only(self):
        # ISF2.1 synthetic arrivals. Automatic and non-defining picks must not
        # supplement or compete with the single manual pick.
        row = list(" " * 245)
        for i,value in [(10,"ANMO"),(16," 40.00"),(29,"P"),(38,"2019/01/01 00:10:00.000"),
                        (92,"T"),(118,"m__"),(135,"123456789"),(145,"NEIC"),
                        (157,"123456780"),(197,"BHZ"),(208,"0.0000 40.0000")]:
            row[i:i+len(value)] = value
        pick = ''.join(row)
        events = {'test':(datetime(2019,1,1),(0,0),{'ANMO':(600,[None]*4+[0,40])},20)}
        with patch('reviewed.bulletin',side_effect=[[pick,pick.replace('m__','a__'),
                                                      pick.replace('T','_')],[],[]]):
            picks,ids = arrivals(events)
        self.assertEqual(picks,{('test','ANMO'):600})
        self.assertEqual(ids['test','ANMO'],('123456789','123456780','BHZ'))

    def test_both_choices(self):
        row = [0,1,2,3,20]
        for last,expected in [(24,False),(25,True),(5,False),(None,False)]:
            self.assertEqual(compare('test',[row,[0,1,2,3,last]],-1),expected)
        self.assertFalse(compare('test',[row,[0,1,2,8,25]],-1))
