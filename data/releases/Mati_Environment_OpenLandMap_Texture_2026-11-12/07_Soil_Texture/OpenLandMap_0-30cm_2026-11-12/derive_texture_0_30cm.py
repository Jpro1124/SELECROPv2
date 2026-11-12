"""Derive a depth-averaged USDA texture class from v02 percentage rasters.

python derive_texture_0_30cm.py --inputs fraction_inputs --boundary boundary.geojson --output OUTPUT
The six input TIFFs must be co-registered sand/clay at point depths 0,10,30 cm.
"""
import argparse,csv,hashlib,json,shutil,xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
import rasterio
import shapely
from shapely.geometry import shape,mapping
from shapely.ops import unary_union
from rasterio.features import rasterize

LABELS={1:'Clay',2:'Silty clay',3:'Sandy clay',4:'Clay loam',5:'Silty clay loam',
        6:'Sandy clay loam',7:'Loam',8:'Silt loam',9:'Sandy loam',10:'Silt',11:'Loamy sand',12:'Sand'}
COLORS=['d5c36b','b96947','9d3706','ae868f','f86714','46d143','368f20','3e5a14','ffd557','fff72e','ff5a9d','ff005b']
BASE='Mati_Soil_Texture_OpenLandMap_Derived_0-30cm_AllOverlap'

def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def classify(sand,silt,clay):
    """USDA Soil Survey Manual 2017, chapter 3, pp.122–124.

    No ordering-based tie-breaking: every valid composition must match exactly
    one class using the published open/closed limits.
    """
    s=np.asarray(sand);si=np.asarray(silt);c=np.asarray(clay)
    rules={
        12:si+1.5*c<15,
        11:(si+1.5*c>=15)&(si+2*c<30),
        9:(((c>=7)&(c<20)&(s>52))|((c<7)&(si<50)))&(si+2*c>=30),
        7:(c>=7)&(c<27)&(si>=28)&(si<50)&(s<=52),
        8:((si>=50)&(c>=12)&(c<27))|((si>=50)&(si<80)&(c<12)),
        10:(si>=80)&(c<12),
        6:(c>=20)&(c<35)&(si<28)&(s>45),
        4:(c>=27)&(c<40)&(s>20)&(s<=45),
        5:(c>=27)&(c<40)&(s<=20),
        3:(c>=35)&(s>45),
        2:(c>=40)&(si>=40),
        1:(c>=40)&(s<=45)&(si<40)}
    hits=np.zeros(s.shape,dtype='uint8');result=np.zeros(s.shape,dtype='uint8')
    for code,condition in rules.items():
        hits+=condition.astype('uint8');result[condition]=code
    return result,hits

def classifier_checks():
    # Interior examples for all 12 USDA classes, plus documented boundary cases.
    cases=[(20,20,60,1),(10,45,45,2),(55,5,40,3),(35,30,35,4),
           (10,55,35,5),(60,15,25,6),(40,40,20,7),(20,65,15,8),
           (60,30,10,9),(5,90,5,10),(85,10,5,11),(95,3,2,12),
           (45,28,27,4),(20,40,40,2),(45,15,40,1),(52,28,20,7),
           (80,20,0,11),(70,30,0,9),(20,80,0,10)]
    vals=np.array(cases)
    got,hits=classify(vals[:,0],vals[:,1],vals[:,2])
    assert np.array_equal(got,vals[:,3]) and np.all(hits==1),(got,vals[:,3])
    # Exhaustive 0.5 percentage-point lattice across the complete triangle.
    s,c=np.meshgrid(np.arange(201),np.arange(201));good=s+c<=200
    s=s[good]/2;c=c[good]/2;si=100-s-c
    _,hits=classify(s,si,c)
    assert np.all(hits==1),np.unique(hits,return_counts=True)
    return {'reference_examples_and_boundaries':len(cases),'triangle_lattice_compositions':len(s),
            'every_test_composition_exactly_one_class':True}

def mask_geometry(g,t,shape_):
    assert t.b==0 and t.d==0 and t.a>0 and t.e<0
    rr,cc=np.indices(shape_)
    x=t.c+cc*t.a;y=t.f+rr*t.e
    boxes=shapely.box(x,y+t.e,x+t.a,y)
    shapely.prepare(g)
    intersects=shapely.intersects(g,boxes);full=shapely.covers(g,boxes)
    f=np.zeros(shape_,dtype='float64');f[full]=1
    edge=intersects&~full
    f[edge]=shapely.area(shapely.intersection(boxes[edge],g))/abs(t.a*t.e)
    keep=f>0
    centres=shapely.points(x+t.a/2,y+t.e/2)
    inside=shapely.covers(g,centres)
    rasterized=rasterize([(mapping(g),1)],out_shape=shape_,transform=t,all_touched=True)>0
    assert not np.any(keep&~rasterized)
    relative_area_error=abs(float(f.sum()*abs(t.a*t.e))-g.area)/g.area
    assert relative_area_error<1e-9
    return keep,np.clip(f,0,1),inside,relative_area_error

def main():
    ap=argparse.ArgumentParser()
    for name in ['inputs','boundary','output']:ap.add_argument('--'+name,required=True)
    args=ap.parse_args();inputs=Path(args.inputs);out=Path(args.output);out.mkdir(parents=True,exist_ok=True)
    g=unary_union([shape(f['geometry']) for f in json.loads(Path(args.boundary).read_text())['features']])
    assert g.is_valid
    files=[inputs/f'{prop}_{d}cm.tif' for prop in ['sand','clay'] for d in [0,10,30]]
    arrays=[];masks=[];provenance=[]
    for path in files:
        with rasterio.open(path) as src:
            if not arrays:profile=src.profile.copy();transform=src.transform;shape_=src.shape
            assert src.crs.to_epsg()==4326 and src.transform==transform and src.shape==shape_
            assert src.nodata==255 and src.count==1
            arrays.append(src.read(1).astype('int32'));masks.append(src.read_masks(1)>0)
            provenance.append({'file':path.name,'sha256':digest(path),**src.tags()})
    raw=np.stack(arrays);available=np.all(np.stack(masks),axis=0)
    sand=raw[:3];clay=raw[3:];silt=100-sand-clay
    physically_valid=np.all((sand>=0)&(sand<=100)&(clay>=0)&(clay<=100)&(silt>=0)&(silt<=100),axis=0)
    keep,coverage,inside,area_error=mask_geometry(g,transform,shape_)
    valid=keep&available&physically_valid
    # Depth integral: 10*(f0+f10)/2 + 20*(f10+f30)/2, divided by 30.
    # Integer numerators keep exact thresholds before division by six.
    weighted_sand=sand[0]+3*sand[1]+2*sand[2]
    weighted_clay=clay[0]+3*clay[1]+2*clay[2]
    weighted_silt=600-weighted_sand-weighted_clay
    means=np.stack([weighted_sand,weighted_silt,weighted_clay])/6.0
    independent_sand=(10*(sand[0]+sand[1])/2+20*(sand[1]+sand[2])/2)/30
    independent_clay=(10*(clay[0]+clay[1])/2+20*(clay[1]+clay[2])/2)/30
    assert np.allclose(means[0][valid],independent_sand[valid],atol=1e-12,rtol=0)
    assert np.allclose(means[2][valid],independent_clay[valid],atol=1e-12,rtol=0)
    assert np.allclose(means[:,valid].sum(axis=0),100,atol=1e-12)
    codes=np.zeros(shape_,dtype='uint8')
    codes[valid],hits=classify(means[0][valid],means[1][valid],means[2][valid])
    assert np.all(hits==1) and np.all(codes[valid]>0)
    testing=classifier_checks()
    qa=np.zeros(shape_,dtype='uint8');qa[keep&~available]=2
    qa[keep&available&~physically_valid]=3;qa[valid]=1
    profile.update(driver='GTiff',dtype='uint8',nodata=0,count=1,compress='deflate',
                   tiled=True,blockxsize=256,blockysize=256,interleave='band')
    tags={'PRODUCT':'Derived depth-averaged USDA soil texture class, 0–30 cm',
        'SOURCE':'OpenLandMap mean sand and clay percentage rasters, v02, point depths 0/10/30 cm',
        'DERIVATION':'For each percentage: (F0+3*F10+2*F30)/6; then USDA classification',
        'DEPTH_INTERVAL_CM':'0-30','DEPTH_MODEL':'Piecewise linear between 0,10,30 cm; depth-weighted, not soil-mass-weighted',
        'SILT_METHOD':'100 minus sand minus clay; invalid compositions excluded',
        'BOUNDARY':'HDX v03; union of 26 Mati barangays; PH1102509; valid_on 2025-02-13',
        'BOUNDARY_MASK_POLICY':'Whole provider-grid cells with exact positive-area overlap; centres may be outside',
        'NODATA_POLICY':'0; outside overlap or any required input missing/invalid; no gap filling',
        'GRID_POLICY':'Provider v02 fraction grid preserved; no horizontal resampling',
        'CLASS_LABELS':json.dumps(LABELS),'CLASSIFICATION_REFERENCE':'USDA Soil Survey Manual 2017 chapter 3 pp.122–124',
        'RELEASE_DATE':'2026-11-12','LICENSE':'CC-BY-SA-4.0 for OpenLandMap data and derivative; boundary provider terms apply',
        'STATUS':'Study-derived estimate; not an official published OpenLandMap 0–30 cm layer'}
    with rasterio.open(out/(BASE+'.tif'),'w',**profile) as dst:
        dst.write(codes,1);dst.set_band_description(1,'USDA_texture_derived_0_30cm');dst.update_tags(**tags)
        dst.write_colormap(1,{0:(0,0,0,0),**{c:tuple(bytes.fromhex(COLORS[c-1]))+(255,) for c in LABELS}})
    fp=profile.copy();fp.update(dtype='float32',nodata=-9999,predictor=3,count=3)
    with rasterio.open(out/'Mati_OpenLandMap_Derived_0-30cm_Sand_Silt_Clay_Percent.tif','w',**fp) as dst:
        dst.write(np.where(valid[None,:,:],means,-9999).astype('float32'))
        dst.update_tags(**tags,UNITS='percent; fractions sum to 100 within floating-point precision')
        for i,name in enumerate(['sand_percent','silt_percent','clay_percent'],1):dst.set_band_description(i,name)
    fp.update(count=1)
    with rasterio.open(out/(BASE+'_Mati_Coverage_Fraction.tif'),'w',**fp) as dst:
        dst.write(np.where(keep,coverage,-9999).astype('float32'),1)
        dst.set_band_description(1,'Mati_coverage_fraction')
        dst.update_tags(PURPOSE='Geometry helper, not predictor; includes soil-source NoData locations',
            METHOD='Polygon/cell intersection fraction in geographic coordinate units; not physical area weights')
    with rasterio.open(out/'Mati_OpenLandMap_Derived_0-30cm_Data_Status.tif','w',**profile) as dst:
        dst.write(qa,1);dst.set_band_description(1,'data_status')
        dst.update_tags(CODES='0 outside overlap; 1 valid estimate; 2 required source missing; 3 invalid source composition')
    root=ET.Element('qgis',version='3.44');pipe=ET.SubElement(root,'pipe')
    renderer=ET.SubElement(pipe,'rasterrenderer',type='paletted',band='1',opacity='1',alphaBand='-1')
    ET.SubElement(renderer,'rasterTransparency');palette=ET.SubElement(renderer,'colorPalette')
    ET.SubElement(palette,'paletteEntry',value='0',alpha='0',color='#000000',label='NoData')
    for code,name in LABELS.items():ET.SubElement(palette,'paletteEntry',value=str(code),alpha='255',color='#'+COLORS[code-1],label=name)
    ET.SubElement(pipe,'rasterresampler',maxOversampling='2')
    ET.ElementTree(root).write(out/(BASE+'.qml'),encoding='UTF-8',xml_declaration=True)
    with (out/'OpenLandMap_Texture_Legend.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['code','texture','color_hex'])
        for code,name in LABELS.items():w.writerow([code,name,'#'+COLORS[code-1]])
    class_stats=[]
    with (out/'Mati_Derived_0-30cm_Texture_Class_Counts.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['code','texture','valid_whole_cell_count','valid_centres_outside_mati'])
        for code in sorted(np.unique(codes[valid])):
            select=valid&(codes==code)
            record={'code':int(code),'texture':LABELS[int(code)],'valid_cells':int(select.sum()),
                'valid_centres_outside_mati':int((select&~inside).sum())}
            class_stats.append(record);w.writerow(record.values())
    validation={'derived_product':tags,'crs':'EPSG:4326','shape_rows_columns':list(shape_),
        'transform':list(transform)[:6],'resolution_degrees':list((transform.a,-transform.e)),
        'boundary_sha256':digest(args.boundary),'counts':{
            'all_positive_overlap_cells':int(keep.sum()),'valid_estimates':int(valid.sum()),
            'required_source_nodata_within_overlap':int((keep&~available).sum()),
            'invalid_composition_within_available_overlap':int((keep&available&~physically_valid).sum()),
            'valid_cell_centres_outside_mati':int((valid&~inside).sum()),
            'partial_overlap_cells':int((keep&(coverage<1)).sum())},
        'class_counts':class_stats,'classifier_checks':testing,'input_subsets':provenance,
        'checks':{'all_six_inputs_coregistered':True,'all_valid_depth_compositions_sum_to_100':True,
                 'independent_trapezoid_formula_matches_weights':True,'all_valid_predictions_classified_once':True,
                 'all_touched_rasterization_covers_all_positive_cells':True,
                 'exact_coverage_area_relative_error':area_error,'resampling':'none','gap_filling':'none'}}
    for name in [BASE+'.tif','Mati_OpenLandMap_Derived_0-30cm_Sand_Silt_Clay_Percent.tif',
                 BASE+'_Mati_Coverage_Fraction.tif','Mati_OpenLandMap_Derived_0-30cm_Data_Status.tif']:
        with rasterio.open(out/name) as check:
            assert check.shape==shape_ and check.transform==transform
            if name==BASE+'.tif':assert np.array_equal(check.read(1),codes)
            elif 'Sand_Silt' in name:
                re=check.read();assert np.allclose(re[:,valid],means[:,valid],atol=4e-6)
                assert np.allclose(re[:,valid].sum(axis=0),100,atol=1e-5)
            elif 'Coverage' in name:assert np.array_equal(check.read(1)>0,keep)
            else:assert np.array_equal(check.read(1),qa)
    validation['checks']['all_four_output_rasters_reopened_and_verified']=True
    (out/'Derivation_Validation.json').write_text(json.dumps(validation,indent=2)+'\n')
    shutil.copyfile(args.boundary,out/'Mati_City_Boundary.geojson')
    shutil.copyfile(__file__,out/'derive_texture_0_30cm.py')
    shutil.copytree(inputs,out/'source_inputs',dirs_exist_ok=True)
    print(json.dumps({'counts':validation['counts'],'classes':class_stats,'shape':shape_,'classifier_checks':testing},indent=2))

if __name__=='__main__':main()
