import json
import unittest
from datetime import date
from pathlib import Path
from astral import Observer
from astral.sun import sun
from app_harmonics import predict,TZ
from activity import hourly_activity


class ScreenshotRegressionTests(unittest.TestCase):
    def setUp(self):
        self.params=json.loads(Path(__file__).with_name('auckland-harmonics.json').read_text())

    def test_activity_and_tides_match_three_app_dates(self):
        fixtures=[
            (date(2026,11,25),[[5,8],[10,12],[18,21],[22,24]],[165,530,920,1265],[.2,2.4,.3,2.4]),
            (date(2026,12,2),[],[170,545,920,1305],[2.1,.4,2.3,.4]),
            (date(2026,12,3),[[1,3],[5,7],[14,15],[18,20]],[235,605,980,1365],[2.1,.5,2.2,.4]),
        ]
        for day,windows,times,heights in fixtures:
            with self.subTest(day=day):
                points,peaks=predict(day,self.params['hc'],self.params['datum'])
                solar=sun(Observer(-36.8556,174.7653),date=day,tzinfo=TZ)
                result=hourly_activity(day,points,peaks,solar['sunrise'],solar['sunset'])
                self.assertEqual(result['blue_windows'],windows)
                self.assertEqual(len(result['hourly_scores']),24)
                today=[(round(h*60),round(v,1)) for h,v in peaks if 0<=h<24]
                self.assertEqual(today,list(zip(times,heights)))

    def test_prediction_matches_app_numerical_reference(self):
        points,_=predict(date(2026,12,3),self.params['hc'],self.params['datum'])
        values={round(h*60):v for h,v in points}
        # Independent Java calculation from the App's OLAT routine, not this port.
        for minute,expected in [(235,2.0640611),(605,.5008863),(980,2.1805994),(1365,.4447533)]:
            self.assertAlmostEqual(values[minute],expected,places=6)

    def test_missing_samples_fail_instead_of_inventing_activity(self):
        day=date(2026,12,3)
        points,peaks=predict(day,self.params['hc'],self.params['datum'])
        solar=sun(Observer(-36.8556,174.7653),date=day,tzinfo=TZ)
        with self.assertRaises(ValueError):
            hourly_activity(day,[p for p in points if p[0]!=1],peaks,solar['sunrise'],solar['sunset'])
