"""Reproduce the nine reference-agreement estimates from the deposited Excel only.

Python 3.10+ standard library; no imagery, internet or optional Excel library.
"""
import argparse,collections,csv,json,math,posixpath,zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

NS={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
REL='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
CLASSES={'Built-up','Water','Sebkha','Bare','Cropland(+fallow)','Forest','Rangeland'}

def read_sheet(path,name):
    with zipfile.ZipFile(path) as z:
        wb=ET.fromstring(z.read('xl/workbook.xml'))
        sheet=next(s for s in wb.find('s:sheets',NS) if s.get('name')==name)
        rels=ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
        target=next(r.get('Target') for r in rels if r.get('Id')==sheet.get('{'+REL+'}id'))
        target=target.lstrip('/') if target.startswith('/') else posixpath.normpath('xl/'+target)
        shared=[]
        if 'xl/sharedStrings.xml' in z.namelist():
            shared=[''.join(x.itertext()) for x in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        result=[]
        for row in ET.fromstring(z.read(target)).findall('s:sheetData/s:row',NS):
            cells={}
            for c in row:
                letters=''.join(x for x in c.get('r','') if x.isalpha());idx=0
                for ch in letters:idx=idx*26+ord(ch)-64
                v=c.find('s:v',NS);inline=c.find('s:is',NS)
                value=v.text if v is not None else ''.join(inline.itertext()) if inline is not None else ''
                if c.get('t')=='s':value=shared[int(value)]
                cells[idx-1]=value or ''
            result.append(cells)
        header=result[0];return [{header[i]:row.get(i,'') for i in header} for row in result[1:]]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workbook',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--expected',type=Path)
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    if a.workbook.resolve().parent==a.out.resolve():raise SystemExit('Choose an output directory separate from the workbook.')
    rows=read_sheet(a.workbook,'Reference1850');ss=read_sheet(a.workbook,'Strata')
    assert len(rows)==7400 and len({r['id'] for r in rows})==1850
    weights={r['Stratum']:float(r['Area weight']) for r in ss if r['Year']=='2000'}
    assert len(weights)==12 and abs(sum(weights.values())-1)<1e-10
    estimates=[];matrices=[]
    for year in [2000,2015,2022]:
        for name,col in [('I1','I1_class'),('I2','I2_class'),('Unified','final_class')]:
            valid=[r for r in rows if int(r['year'])==year and r[col] in CLASSES]
            oa=var=0;matrix=collections.Counter()
            for h,w in weights.items():
                rr=[r for r in valid if r['stratum']==h];n=len(rr)
                if n<2:raise ValueError(f'Insufficient data: {year}, {name}, stratum {h}')
                ph=sum(r['map_class']==r[col] for r in rr)/n
                oa+=w*ph;var+=w*w*ph*(1-ph)/(n-1)
                for r in rr:matrix[r['map_class'],r[col]]+=w/n
            se=math.sqrt(var)
            estimates.append(dict(year=year,reference=name,N=len(valid),OA=100*oa,lower=100*(oa-1.96*se),upper=100*(oa+1.96*se)))
            matrices.extend(dict(year=year,reference=name,map_class=m,reference_class=c,area_proportion=v) for (m,c),v in sorted(matrix.items()))
    if a.expected:
        expected=json.loads(a.expected.read_text(encoding='utf-8'))['estimates']
        assert len(expected)==len(estimates)
        for x,y in zip(estimates,expected):
            for k in ['year','reference','N']:assert x[k]==y[k],(k,x,y)
            for k in ['OA','lower','upper']:assert abs(x[k]-y[k])<1e-8,(k,x,y)
    for name,rr in [('agreement.csv',estimates),('error_matrices.csv',matrices)]:
        with (a.out/name).open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
    report=dict(points=1850,point_years=7400,verified_estimates=9,expected_checked=bool(a.expected),note='NoData excluded by stratum and year; no 2025 map accuracy; intervals exclude label/date uncertainty.')
    (a.out/'verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report))

if __name__=='__main__':main()
