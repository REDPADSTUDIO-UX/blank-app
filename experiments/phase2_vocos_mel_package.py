"""Build a distinctly versioned MIT source-only diagnostic wheel.

Never masquerades as upstream pip Vocos 0.1.0, never includes Encodec/loaders,
and never changes a production route. The already reviewed exact AST is reused.
"""
import argparse
import base64
import csv
import hashlib
import io
from pathlib import Path
import zipfile

VERSION='0.1.0+redpad.mel1'
SOURCE_SHA256='f5827f41ffd349ad726fe069182cae2d03823f9e9afbee3b9e5eb0b1ac34d6a1'


def build(source,license_text):
    if hashlib.sha256(source).hexdigest()!=SOURCE_SHA256:
        raise ValueError('Exact reviewed MIT source candidate required')
    if hashlib.sha256(license_text).hexdigest()!='8f36ba0c214d4f487ffd7ee0b8528da9b67b459bef2d115de9cd001316589f46':
        raise ValueError('Exact original MIT attribution required')
    dist='vocos-'+VERSION+'.dist-info'
    files={'vocos/_redpad_mel.py':source,'vocos/__init__.py':b'from ._redpad_mel import Vocos\n',
        'vocos/feature_extractors.py':b'from ._redpad_mel import FeatureExtractor, MelSpectrogramFeatures\n',
        'vocos/models.py':b'from ._redpad_mel import Backbone, VocosBackbone\n',
        'vocos/heads.py':b'from ._redpad_mel import FourierHead, ISTFTHead\n',
        dist+'/LICENSE':license_text,
        dist+'/METADATA':('Metadata-Version: 2.1\nName: vocos\nVersion: '+VERSION+'\n'
            'Summary: REDPAD reviewed MIT mel-only research candidate; no trained acceptance\n'
            'License: MIT\nRequires-Dist: torch\nRequires-Dist: torchaudio\n\n').encode(),
        dist+'/WHEEL':b'Wheel-Version: 1.0\nGenerator: redpad-phase2-reviewed-source\nRoot-Is-Purelib: true\nTag: py3-none-any\n'}
    record=io.StringIO();writer=csv.writer(record,lineterminator='\n')
    for name,raw in sorted(files.items()):
        writer.writerow([name,'sha256='+base64.urlsafe_b64encode(hashlib.sha256(raw).digest()).decode().rstrip('='),str(len(raw))])
    writer.writerow([dist+'/RECORD','','']);files[dist+'/RECORD']=record.getvalue().encode()
    output=io.BytesIO()
    with zipfile.ZipFile(output,'w',compression=zipfile.ZIP_DEFLATED) as archive:
        for name,raw in sorted(files.items()):
            info=zipfile.ZipInfo(name,date_time=(2026,11,22,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
            archive.writestr(info,raw)
    return output.getvalue()


def main():
    p=argparse.ArgumentParser();p.add_argument('candidate',type=Path);p.add_argument('license',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    raw=build(a.candidate.read_bytes(),a.license.read_bytes());a.output.write_bytes(raw)
    print('Built distinctly versioned diagnostic wheel, SHA256 '+hashlib.sha256(raw).hexdigest())


if __name__=='__main__':main()
