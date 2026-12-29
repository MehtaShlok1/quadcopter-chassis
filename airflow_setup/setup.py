import json,sys,os,numpy as np,subprocess
rev,U,th,lev,base=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5])
name=f'{rev}_U{U:.0f}_t{th:g}_L{lev}';os.makedirs(name+'/constant/triSurface',exist_ok=True);os.makedirs(name+'/system',exist_ok=True);os.makedirs(name+'/0.orig',exist_ok=True)
d=json.load(open(rev+'.json'))
skip=('prop_','bolts_','long_','short_','tip_','stack_','box_','arm_screws','arm_nuts')
import base64
def arr(v,t):
    if isinstance(v,str): return np.frombuffer(base64.b64decode(v),dtype=t)
    return np.array(v,dtype=t)
sh=d['shapes'];k0=next(iter(sh));
if rev=='probe': pass
t=np.radians(th);groups={}
for b in d['bodies']:
    n=b['id'].split('#')[1]
    if n.startswith(skip): continue
    s=sh[b['shape']];P=arr(s['positions'],np.float32).reshape(-1,3).astype(float);T=arr(s['indices'],np.uint32).reshape(-1,3)
    M=np.array(b['matrix'],float).reshape(4,4); M=M.T
    Q=P@M[:3,:3].T+M[:3,3]
    x,y,z=Q[:,1],-Q[:,0],Q[:,2]-37
    R=np.c_[x*np.cos(t)-z*np.sin(t),y,z*np.cos(t)+x*np.sin(t)]/1000
    g='arms' if n.startswith('arm_') else 'motors' if n.startswith(('motor_','shaft_','nut_')) else 'battery' if n.startswith(('battery','straps','deck')) else 'electronics' if n.startswith(('esc','fc','xiao','receiver')) else 'center'
    groups.setdefault(g,[]).append(R[T])
allt=[]
for g,l in groups.items():
    q=np.concatenate(l);nn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);a=np.linalg.norm(nn,axis=1);q=q[a>1e-14];nn=nn[a>1e-14]/a[a>1e-14][:,None];allt.append(q)
    rec=np.zeros(len(q),dtype=[('n','<3f4'),('v','<9f4'),('a','<u2')]);rec['n']=nn;rec['v']=q.reshape(-1,9)
    open(f'{name}/constant/triSurface/{g}.stl','wb').write(b'\0'*80+np.uint32(len(q)).tobytes()+rec.tobytes())
q=np.concatenate(allt);lo,hi=q.reshape(-1,3).min(0),q.reshape(-1,3).max(0)
import matplotlib;matplotlib.use('Agg')
from PIL import Image,ImageDraw
im=Image.new('1',(4000,2000));dr=ImageDraw.Draw(im);sc=10000
for tr in q: dr.polygon([((p[1]+.2)*sc,(p[2]+.1)*sc) for p in tr],fill=1)
A=np.array(im).sum()/sc**2
json.dump(dict(rev=rev,U=U,theta=th,A=float(A),lo=list(lo),hi=list(hi)),open(name+'/info.json','w'));print(name,'frontal area m2',round(A,5),'bbox',lo.round(3),hi.round(3))
H=lambda c,o:'FoamFile{version 2.0;format ascii;class '+c+';object '+o+';}\n'
import re
W=lambda f,s:open(f'{name}/{f}','w').write(s if 'fvS' in f else re.sub(r'(?<=[A-Za-z0-9])([\[(])',r' \1',s))
nx,ny,nz=round(2.8/base),round(.8/base),round(1.6/base)
W('system/blockMeshDict',H('dictionary','blockMeshDict')+f'''scale 1;vertices((-0.8 0 -0.8)(2 0 -0.8)(2 0.8 -0.8)(-0.8 0.8 -0.8)(-0.8 0 0.8)(2 0 0.8)(2 0.8 0.8)(-0.8 0.8 0.8));
blocks(hex(0 1 2 3 4 5 6 7)({nx} {ny} {nz})simpleGrading(1 1 1));edges();
boundary(inlet{{type patch;faces((0 4 7 3));}} outlet{{type patch;faces((1 2 6 5));}} sym{{type symmetryPlane;faces((0 1 5 4));}} sides{{type patch;faces((3 7 6 2)(0 3 2 1)(4 5 6 7));}});mergePatchPairs();''')
gs=list(groups)
W('system/snappyHexMeshDict',H('dictionary','snappyHexMeshDict')+'castellatedMesh true;snap true;addLayers false;geometry{'+''.join(f'{g}.stl{{type triSurfaceMesh;name {g};}}' for g in gs)+f'near{{type searchableBox;min(-0.19 -1 -0.12);max(0.30 0.20 0.12);}} wake{{type searchableBox;min(-0.25 -1 -0.18);max(0.75 0.25 0.18);}}}}'+
f'castellatedMeshControls{{maxLocalCells 3000000;maxGlobalCells 4000000;minRefinementCells 5;maxLoadUnbalance 0.1;nCellsBetweenLevels 3;features();refinementSurfaces{{'+''.join(f'{g}{{level({lev} {lev});patchInfo{{type wall;}}}}' for g in gs)+f'}}resolveFeatureAngle 30;refinementRegions{{near{{mode inside;levels((1e15 {lev-2}));}}wake{{mode inside;levels((1e15 {lev-3}));}}}}locationInMesh(-0.6013 0.3017 0.4021);allowFreeStandingZoneFaces true;}}'
'snapControls{nSmoothPatch 3;tolerance 2;nSolveIter 40;nRelaxIter 5;nFeatureSnapIter 10;implicitFeatureSnap true;explicitFeatureSnap false;multiRegionFeatureSnap false;}addLayersControls{relativeSizes true;layers{}expansionRatio 1.2;finalLayerThickness 0.3;minThickness 0.1;nGrow 0;featureAngle 60;nRelaxIter 3;nSmoothSurfaceNormals 1;nSmoothNormals 3;nSmoothThickness 10;maxFaceThicknessRatio 0.5;maxThicknessToMedialRatio 0.3;minMedianAxisAngle 90;nBufferCellsNoExtrude 0;nLayerIter 50;}'
'meshQualityControls{maxNonOrtho 65;maxBoundarySkewness 20;maxInternalSkewness 4;maxConcave 80;minVol 1e-14;minTetQuality 1e-15;minArea -1;minTwist 0.02;minDeterminant 0.001;minFaceWeight 0.05;minVolRatio 0.01;minTriangleTwist -1;nSmoothScale 4;errorReduction 0.75;}mergeTolerance 1e-6;')
W('system/decomposeParDict',H('dictionary','decomposeParDict')+'numberOfSubdomains 2;method hierarchical;hierarchicalCoeffs{n (2 1 1);order xyz;}')
W('system/fvSchemes',H('dictionary','fvSchemes')+'ddtSchemes{default steadyState;}gradSchemes{default cellLimited Gauss linear 1;}divSchemes{default none;div(phi,U) bounded Gauss linearUpwind grad(U);div(phi,k) bounded Gauss upwind;div(phi,omega) bounded Gauss upwind;div((nuEff*dev2(T(grad(U))))) Gauss linear;div(div(phi,U)) Gauss linear;}laplacianSchemes{default Gauss linear limited 0.5;}interpolationSchemes{default linear;}snGradSchemes{default limited 0.5;}wallDist{method meshWave;}')
W('system/fvSolution',H('dictionary','fvSolution')+'solvers{p{solver GAMG;smoother GaussSeidel;tolerance 1e-7;relTol 0.05;}Phi{$p;}"(U|k|omega)"{solver smoothSolver;smoother symGaussSeidel;tolerance 1e-8;relTol 0.1;}}SIMPLE{consistent yes;nNonOrthogonalCorrectors 0;pRefCell 0;pRefValue 0;}potentialFlow{nNonOrthogonalCorrectors 5;}relaxationFactors{equations{U 0.8;k 0.7;omega 0.7;}fields{p 0.8;}}')
pt='('+' '.join(gs)+')'
def fo(n,ps): return f'{n}{{type forces;libs(forces);writeControl timeStep;writeInterval 1;patches({ps});rho rhoInf;rhoInf 1.225;CofR(0 0 0);log false;}}'
W('system/controlDict',H('dictionary','controlDict')+'application simpleFoam;startFrom latestTime;startTime 0;stopAt endTime;endTime 500;deltaT 1;writeControl timeStep;writeInterval 500;purgeWrite 1;writeFormat binary;writePrecision 7;runTimeModifiable true;functions{'+fo('all',' '.join(gs))+''.join(fo('f_'+g,g) for g in gs)+'}')
W('constant/transportProperties',H('dictionary','transportProperties')+'transportModel Newtonian;nu 1.5e-5;')
W('constant/turbulenceProperties',H('dictionary','turbulenceProperties')+'simulationType RAS;RAS{RASModel kOmegaSST;turbulence on;printCoeffs off;}')
k=1.5*(.005*U)**2;om=k/(1.5e-5*5)
wl='"('+'|'.join(gs)+')"'
W('0.orig/U',H('volVectorField','U')+f'dimensions[0 1 -1 0 0 0 0];internalField uniform({U} 0 0);boundaryField{{inlet{{type fixedValue;value $internalField;}}"proc.*"{{type processor;value $internalField;}}outlet{{type inletOutlet;inletValue uniform(0 0 0);value $internalField;}}sym{{type symmetryPlane;}}sides{{type slip;}}{wl}{{type noSlip;}}}}')
W('0.orig/p',H('volScalarField','p')+f'dimensions[0 2 -2 0 0 0 0];internalField uniform 0;boundaryField{{inlet{{type zeroGradient;}}"proc.*"{{type processor;value $internalField;}}outlet{{type fixedValue;value uniform 0;}}sym{{type symmetryPlane;}}sides{{type slip;}}{wl}{{type zeroGradient;}}}}')
for f,v,dim,wf in(('k',k,'0 2 -2',f'type kqRWallFunction;value uniform {k};'),('omega',om,'0 0 -1',f'type omegaWallFunction;value uniform {om};'),('nut',k/om,'0 2 -1','type nutUSpaldingWallFunction;value uniform 0;')):
    io='type calculated;value $internalField;' if f=='nut' else 'type fixedValue;value $internalField;'
    oo='type calculated;value $internalField;' if f=='nut' else 'type inletOutlet;inletValue $internalField;value $internalField;'
    W('0.orig/'+f,H('volScalarField',f)+f'dimensions[{dim} 0 0 0 0];internalField uniform {v};boundaryField{{inlet{{{io}}}"proc.*"{{type processor;value $internalField;}}outlet{{{oo}}}sym{{type symmetryPlane;}}sides{{type slip;}}{wl}{{{wf}}}}}')
