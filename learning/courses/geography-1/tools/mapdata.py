"""Natural Earth, USGS and WMO downloads -> the small files the book's maps are drawn from."""
import json,csv,re,sys,math
OUT=sys.argv[1]
def rings(f):
    g=f['geometry']; return [p[0] for p in ([g['coordinates']] if g['type']=='Polygon' else g['coordinates'])]
def thin(r,nd):
    out=[]
    for x,y in r:
        q=[round(x,nd),round(y,nd)]
        if not out or out[-1]!=q: out.append(q)
    return out
def dp(r,eps):
    if len(r)<3: return r
    (x0,y0),(x1,y1)=r[0],r[-1]; L=math.hypot(x1-x0,y1-y0); m,k=0,0
    for i in range(1,len(r)-1):
        x,y=r[i]; e=abs((x1-x0)*(y0-y)-(x0-x)*(y1-y0))/L if L else math.hypot(x-x0,y-y0)
        if e>m: m,k=e,i
    return dp(r[:k+1],eps)[:-1]+dp(r[k:],eps) if m>eps else [r[0],r[-1]]
land=[thin(r,1) for f in json.load(open('ne/ne_110m_land.geojson'))['features'] for r in rings(f)]
boxes={'southasia':(72,16,100,36),'malacca':(94,-8,120,12)}
def inside(r,b): return any(b[0]-3<=x<=b[2]+3 and b[1]-3<=y<=b[3]+3 for x,y in r)
L50=[r for f in json.load(open('ne/ne_50m_land.geojson'))['features'] for r in rings(f)]
regions={}
for k,b in boxes.items():
    regions[k]={'box':b,'land':[]}
    for r in L50:
        if inside(r,b):
            # clip far-away coast coarsely: keep near points, thin the rest
            keep=[p for i,p in enumerate(r) if (b[0]-4<=p[0]<=b[2]+4 and b[1]-4<=p[1]<=b[3]+4) or i%60==0]
            t=thin(dp(keep,0.04),2)
            if len(t)>3: regions[k]['land'].append(t)
riv=[]
for f in json.load(open('ne/ne_50m_rivers_lake_centerlines.geojson'))['features']:
    g=f['geometry']; ls=[g['coordinates']] if g['type']=='LineString' else g['coordinates']
    for l in ls:
        if inside(l,boxes['southasia']): riv.append([f['properties']['name'],thin(dp(l,0.04),2)])
print(sorted(set(str(r[0]) for r in riv)))
regions['southasia']['rivers']=[r for r in riv if r[0] in ('Ganges','Brahmaputra','Meghna','Padma','Yarlung','Jamuna','Yamuna','Yarlung Zangbo','Dihang','Hugli','Hooghly','Damqog Kanbab')]
date=[]
for f in json.load(open('ne/geolines.geojson'))['features']:
    if 'Date' in f['properties']['name']: date=[thin(dp(l,.1),1) for l in f['geometry']['coordinates']]
sub={}
for f in json.load(open('ne/a1.geojson'))['features']:
    p=f['properties']
    if p.get('adm0_a3')=='MEX' and p['name']: sub[p['iso_3166_2'].replace('DIF','CMX')]=[t for t in (thin(dp(r,.04),2) for r in rings(f) if len(r)>60 or len(rings(f))==1) if len(t)>3]
# INEGI census 2020 population and state areas, as tabled on Wikipedia
import html
t=open('mxw.html').read(); tb=re.findall(r'(?s)<table.*?</table>',t)[1]
code={'Aguascalientes':'AGU','Baja California':'BCN','Baja California Sur':'BCS','Campeche':'CAM','Chiapas':'CHP','Chihuahua':'CHH','Coahuila':'COA','Colima':'COL','Durango':'DUR','Guanajuato':'GUA','Guerrero':'GRO','Hidalgo':'HID','Jalisco':'JAL','México':'MEX','Mexico City':'CMX','Michoacán':'MIC','Morelos':'MOR','Nayarit':'NAY','Nuevo León':'NLE','Oaxaca':'OAX','Puebla':'PUE','Querétaro':'QUE','Quintana Roo':'ROO','San Luis Potosí':'SLP','Sinaloa':'SIN','Sonora':'SON','Tabasco':'TAB','Tamaulipas':'TAM','Tlaxcala':'TLA','Veracruz':'VER','Yucatán':'YUC','Zacatecas':'ZAC'}
states=[]
for r in re.findall(r'(?s)<tr.*?</tr>',tb):
    c=[re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',x))).strip() for x in re.findall(r'(?s)<t[hd].*?</t[hd]>',r)]
    n=next((k for k in sorted(code,key=len,reverse=True) if len(c)>3 and c[1].startswith(k)),None)
    if not n or c[0].startswith('Mexico total'): continue
    nums=[x for x in c[2:] if re.fullmatch(r'[\d,.]+',x)]
    states.append({'code':'MX-'+code[n],'name':'State of Mexico' if n=='México' else n,'area':float(nums[0].replace(',','')),'pop':int(nums[3].replace(',',''))})
print(len(states),sum(s['pop'] for s in states),set(s['code'] for s in states)^set(sub))
quakes=[[round(float(r['latitude']),1),round(float(r['longitude']),1),float(r['mag'])] for r in csv.DictReader(open('quakes.csv'))]
json.dump({'land':land,'dateline':date,'quakes':quakes},open(OUT+'/world.json','w'),separators=(',',':'))
json.dump(regions,open(OUT+'/regions.json','w'),separators=(',',':'),ensure_ascii=False)
json.dump({'shapes':sub,'states':states},open(OUT+'/mexico.json','w'),separators=(',',':'),ensure_ascii=False)
clim={}
for i,n in ((251,'Nairobi'),(520,'Mombasa'),(291,'Quito'),(23,'Tromsø'),(583,'Nuuk'),(234,'Singapore'),(183,'Tokyo'),(410,'Griffith'),(248,'Cairo'),(1163,'Dhaka')):
    d=json.load(open(f'wmo_{i}.json'))['city']; m=d['climate']['climateMonth']
    clim[n]={'who':d['member']['orgName'],'years':'–'.join(str(d['climate'][k]) for k in ('datab','datae') if d['climate'][k]),'temp':[round((float(x['minTemp'])+float(x['maxTemp']))/2,1) for x in m],'rain':[float(x['rainfall']) for x in m]}
P={'Quito':(-0.213,-78.502),'Nuuk':(64.198,-51.733),'London':(51.502,-.119),'Tromsø':(69.635,18.992),'Cairo':(30.052,31.248),'Nairobi':(-1.281,36.815),'Kathmandu':(27.719,85.315),'Dhaka':(23.725,90.407),'Singapore':(1.295,103.854),'Tokyo':(35.687,139.749),'Griffith':(-34.290,146.040),'Kiritimati':(1.867,-157.333),'Mexico City':(19.444,-99.133),'Aswan':(24.088,32.899),'Tarawa':(1.417,173.0),'Midway':(28.217,-177.367),'Honolulu':(21.307,-157.858),'New York':(40.752,-73.982),'Bergen':(60.38,5.33),'Mombasa':(-4.038,39.688)}
json.dump({'_comment':'Latitude and longitude in degrees, north and east positive. Natural Earth populated places; Kiritimati, Tarawa, Midway and Honolulu from the IANA time zone table (public domain).','places':P,'climate':clim},open(OUT+'/places.json','w'),indent=1,ensure_ascii=False)
# areas on the globe, from the 1:110 million countries
def area(ring):
    return abs(sum(math.radians(l2-l1)*(2+math.sin(math.radians(p1))+math.sin(math.radians(p2))) for (l1,p1),(l2,p2) in zip(ring,ring[1:]+ring[:1]))*6371.0088**2/2)
size={'Greenland':0,'Africa':0}
for f in json.load(open('ne/ne_110m_admin_0_countries.geojson'))['features']:
    g=f['geometry']; polys=[g['coordinates']] if g['type']=='Polygon' else g['coordinates']
    a=sum(area(p[0])-sum(area(h) for h in p[1:]) for p in polys)
    if f['properties']['CONTINENT']=='Africa': size['Africa']+=a
    if f['properties']['NAME']=='Greenland': size['Greenland']+=a
json.dump({'_comment':"Square kilometers on the globe, from the outlines of Natural Earth's 1:110 million countries.",'areas':{k:round(v) for k,v in size.items()}},open(OUT+'/areas.json','w'),indent=1)
