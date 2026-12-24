"""Acceptance and counterexamples for the exact, synthetic data."""
import json
import tempfile
import unittest
from pathlib import Path
from geometry import HERE,I,Q,apply,choose,inverse,matrix,product,run,scale,validate

F = HERE/'examples'/'poses.json'
DATA = json.loads(F.read_text(encoding='utf-8'))
A, B = (matrix(DATA[key]) for key in ('X','Y'))

class GeometryTests(unittest.TestCase):
    def test_eight_outcomes(self):
        actual = run()
        self.assertEqual(actual['exact_closures_each'],6)
        labels = {k:v["outcome"] for k,v in actual['cases'].items()}
        self.assertEqual(labels,dict(missing="UNRESOLVED",**{
            "origin-A":"A_ONLY","origin-B":"B_ONLY","nonzero":"A_ONLY",
            "neither":"CONFLICT","loose":"UNRESOLVED",
            "boundary":"A_ONLY","poor-location":"UNRESOLVED"}))
        self.assertEqual(actual['cases']['origin-A']['squared_mm'],['0','265000'])

    def test_one_side_does_not_exchange(self):
        coincidences=[]
        for pair in DATA['pairs']:
            h,c = matrix(pair['H']), matrix(pair['C'])
            coincidences.append(product(inverse(h),B,c)==A)
            self.assertEqual(coincidences[-1],c==inverse(c))
            self.assertNotEqual(product(h,B,inverse(c)),A)
            self.assertNotEqual(product(scale(h,1000),A,c),B)
        # The first board pose is its own inverse. One sample would mislead us.
        self.assertEqual(coincidences,[True,False,False,False,False,False])

    def test_frame_order(self):
        self.assertEqual(apply(A,[15,20,400]),(40,-5,480))
        self.assertEqual(apply(inverse(A),[40,-5,480]),(15,20,400))
        self.assertNotEqual(product(A,B),product(B,A))

    def test_equal_origins_need_nonzero_point(self):
        zturn = matrix([[0,-1,0,0],[1,0,0,0],[0,0,1,0],[0,0,0,1]])
        for p,label in [([0,0,0],"UNRESOLVED"),([0,0,5],"UNRESOLVED"),([5,0,0],"A_ONLY")]:
            observation=dict(camera_mm=p, measured_mm=p,tolerance_mm=0)
            self.assertEqual(choose(I,zturn,observation)['outcome'],label)

    def test_cannot_infer_scale_from_angle(self):
        self.assertEqual(product(scale(A,1000),scale(B,1000)),scale(product(A,B),1000))
        self.assertEqual(scale(scale(A,1000),Q(1,1000)),A)

    def test_broken_association(self):
        rows=json.loads(F.read_text(encoding='utf-8'))
        rows['pairs'][1]['C']=rows['pairs'][0]['C']
        with tempfile.TemporaryDirectory() as path:
            filename=Path(path)/'unpaired.json'
            filename.write_text(json.dumps(rows),encoding='utf-8')
            with self.assertRaisesRegex(ValueError,"does not close"):
                run(filename)

    def test_bad_inputs(self):
        with self.assertRaises(ValueError):
            validate(matrix([[1,0,0,0],[0,-1,0,0],[0,0,1,0],I[3]]))
        with self.assertRaises(ValueError):
            choose(A,B,dict(tolerance_mm=-1,camera_mm=[0]*3,measured_mm=[0]*3))
        with self.assertRaises(ValueError):
            apply(A,[0,0])
        with self.assertRaises(ValueError):
            matrix([[1,0],[0,1]])

if __name__=='__main__':
    unittest.main()
