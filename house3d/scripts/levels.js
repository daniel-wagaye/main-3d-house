/* straight flight with explicit width w (plan axis-aligned) */
function flightW(x0,z0,x1,z1,yb,dz,n,w,mat=M.conc){
  const g=new THREE.Group(); const dx=x1-x0,dzp=z1-z0,horiz=Math.abs(dx)>=Math.abs(dzp);
  const run=horiz?Math.abs(dx):Math.abs(dzp),s=horiz?Math.sign(dx):Math.sign(dzp);
  for(let i=0;i<n;i++){const r0=run*i/n,r1=run*(i+1)/n,c=r0+(r1-r0)/2,t=yb+dz*(i+1)/n,b=yb+dz*i/n;
    if(horiz)g.add(bx(r1-r0+.01,t-b+.01,w,mat,(dx<0?x1:x0)+s*c,b-.01,(z0+z1)/2));
    else g.add(bx(w,t-b+.01,r1-r0+.01,mat,(x0+x1)/2,b-.01,(dzp<0?z1:z0)+s*c));}
  return g;
}
function slopeRail(x,zA,zB,yA,yB,h=0.95){
  const L=Math.hypot(zB-zA,yB-yA),th=Math.atan2(yB-yA,zB-zA);
  const p=bx(.02,h,L,M.glassD,x,(yA+yB)/2+h/2,(zA+zB)/2); p.rotation.x=-th; p.castShadow=false;
  const hr=bx(.05,.05,L,M.rail,x,(yA+yB)/2+h,(zA+zB)/2); hr.rotation.x=-th;
  const g=new THREE.Group(); g.add(p);g.add(hr); return g;
}
/* central dog-leg: west flight up (south->north), north landing, east flight up back to south */
function dogleg(g,base,H){
  const {x0,x1,y0,y1}=WELL, fw=(x1-x0)/2, land=1.4, run=(y1-y0-land), half=H/2, n=Math.max(4,Math.round(H/0.36));
  g.add(bx(x1-x0,.18,land,M.conc,(x0+x1)/2,base+half-.18,y0+land/2));
  for(let i=0;i<n;i++){
    g.add(bx(fw,half*(i+1)/n,run/n+.01,M.marbleStep||M.conc,x0+fw/2,base,y1-run*(i+.5)/n));
    g.add(bx(fw,half*(i+1)/n,run/n+.01,M.conc,x1-fw/2,base+half,y0+land+run*(i+.5)/n));
  }
  g.add(slopeRail(x0+fw,y1,y0+land,base,base+half));
  g.add(slopeRail(x1-fw,y0+land,y1,base+half,base+H));
  g.add(slopeRail(x0,y0,y0+land,base+half,base+half,1.0));
  return g;
}

const LEVELS=[];
function LV(id,name,base,lift){const g=new THREE.Group();LEVELS.push({id,name,base,lift,g});return g;}
const HB=3.3,HG=3.3,H1=2.5,H2=2.9;           // wall heights per level
const ZB=-3.6,Z1=3.6,Z2=6.3,ZR=9.3;          // floor levels (from stair notes)

/* ---------------- BASEMENT (Option 2 layout) : 12.5 x 20.0 ---------------- */
{
const g=LV('B','Basement',ZB,0),B=ZB;
g.add(slab(0,0,12.5,20.0,B,0.25,[],M.conc));
g.add(wall(0,0,12.5,0.2,B,HB,[],M.conc));
g.add(wall(0,0.2,0.2,20.0,B,HB,[],M.conc));
g.add(wall(12.3,0.2,12.5,20.0,B,HB,[],M.conc));
g.add(wall(0,19.8,8.85,20.0,B,HB,[],M.conc));                 // south wall, car opening 8.85-12.5
g.add(wall(0.2,4.9,5.65,5.1,B,HB,[],M.int));                  // kitchen south
g.add(wall(0.2,7.85,4.25,8.05,B,HB,[],M.int));                // store/laundry
g.add(wall(0.2,10.7,5.65,10.9,B,HB,[],M.int));                // kids north
g.add(wall(0.2,13.8,5.85,14.0,B,HB,[{a:5.0,b:5.8,sill:0}],M.int)); // kids south
g.add(wall(4.25,5.1,4.45,7.85,B,HB,[{a:5.8,b:6.7,sill:0}]));  // store door
g.add(wall(4.25,8.05,4.45,10.7,B,HB,[{a:8.6,b:9.5,sill:0}])); // laundry door
g.add(wall(5.65,5.1,5.85,10.7,B,HB,[{a:8.5,b:9.5,sill:0},{a:5.8,b:6.6,sill:0}])); // corridor west
g.add(wall(5.65,10.9,5.85,13.8,B,HB,[{a:11.4,b:12.3,sill:0}]));                    // kids east
g.add(wall(5.85,7.85,8.65,8.05,B,HB,[]));                     // toilet north
g.add(wall(5.85,9.5,8.65,9.7,B,HB,[]));                       // toilet south
g.add(wall(8.65,2.0,8.85,13.8,B,HB,[{a:5.6,b:6.5,sill:0},{a:8.6,b:9.4,sill:0},{a:10.5,b:11.4,sill:0}])); // east wall of core
g.add(wall(5.65,0.2,5.85,2.0,B,HB,[{a:0.5,b:1.4,sill:0}],M.int)); // stair hall door from kitchen
g.add(wall(5.85,1.8,8.85,2.0,B,HB,[{a:6.3,b:8.2,sill:.9,head:2.3}],M.int)); // hall window
g.add(door(5.65,0.5,5.85,1.4,B,2.2,75));
rfloor(0.2,0.2,5.65,4.9,B,'tile','Traditional Kitchen','25.7',L_nm(),g);
rfloor(0.2,5.1,4.25,7.85,B,'conc','Store','10.7',L_nm(),g);
rfloor(0.2,8.05,4.25,10.7,B,'conc','Laundry','10.6',L_nm(),g);
rfloor(0.2,10.9,5.65,13.8,B,'terr','Kids Room','16.4',L_nm(),g);
rfloor(4.45,5.1,8.65,13.8,B,'conc','Corridor','11.1',L_nm(),g);
rfloor(5.85,8.05,8.65,9.5,B,'tile','Toilet','4.1',L_nm(),g);
rfloor(5.85,9.7,8.65,13.8,B,'wood','Maid Room','11.7',L_nm(),g);
rfloor(5.85,0.2,8.65,1.8,B,'conc','Stair Hall','',L_nm(),g);
rfloor(8.85,0.2,12.3,13.8,B,'conc','Parking (3 cars)','',L_nm(),g);
rfloor(0.2,14.0,12.3,19.8,B,'conc','Basement Hall / Driveway','',L_nm(),g);
g.add(F.counter(0.3,0.3,3.3,0.9)); g.add(F.counter(0.3,0.3,0.9,4.3)); g.add(F.cook(2.0,0.6)); g.add(F.sinkIn(1.0,0.6));
g.add(F.fridge(5.2,1.0,-Math.PI/2)); g.add(F.dining(3.3,3.3,0,1.6,0.9,4));
g.add(F.shelf(0.6,6.0,0,2.4)); g.add(F.shelf(3.2,7.55,Math.PI,2.0));
g.add(F.washer(0.7,8.6)); g.add(F.washer(0.7,9.4)); g.add(F.counter(1.3,8.3,4.0,8.6));
g.add(F.bed(1.3,12.4,0,1.0,1.9,M.fabricB)); g.add(F.bed(3.3,12.4,0,1.0,1.9,M.fabricB)); g.add(F.wardrobe(1.9,11.2,0,2.6));
g.add(F.bed(7.0,11.4,0,1.1,1.9,M.fabricA)); g.add(F.toilet(8.3,8.6,-Math.PI/2)); g.add(F.vanity(6.5,8.3,0,1.0));
g.add(F.car(10.2,2.9,0,0,M.carB)); g.add(F.car(10.2,7.8,0,0,M.carA)); g.add(F.car(10.2,12.7,0,0,M.carC));
g.add(flightW(0.3,0.65,5.4,0.65,B,3.6,20,0.9));                 // NW stair up to ground
g.add(slopeRail(1.15,0.7,5.3,B,B+3.5));
}
function L_nm(){return LEVELS[LEVELS.length-1].name;}

/* ---------------- GROUND: 12.5 x 14.0 ---------------- */
{
const g=LV('G','Ground Floor',0,2.2),B=0;
g.add(slab(0,0,12.5,14.1,B,0.25,[[WELL.x0,WELL.y0,WELL.x1,WELL.y1],[0.2,8.7,5.65,13.9],[0.2,7.3,1.3,8.7],[0.2,0.2,5.45,1.1]],M.conc));
g.add(slab(0.6,14.1,12.3,16.0,B+3.35,0.22,[],M.conc));  // portico canopy
g.add(wall(0,0,5.85,0.2,B,HG,[],M.ext));
g.add(wall(12.3,0,12.5,0.2,B,HG,[],M.ext));                             // NE post
g.add(wall(0,0.2,0.2,14.1,B,HG,[{a:1.5,b:5.0,sill:.9,head:2.6}],M.ext));
g.add(wall(12.3,2.0,12.5,14.1,B,HG,[{a:2.6,b:5.6,sill:.9},{a:6.4,b:9.4,sill:.9},{a:10.2,b:11.8,sill:.9}],M.ext));
g.add(wall(0,13.9,5.65,14.1,B,HG,[{a:0.4,b:5.3,sill:0,head:6.6}],M.ext)); // double-height glass
g.add(glaze(0.4,13.9,5.3,14.1,0,0,6.6));
g.add(wall(8.85,12.2,12.5,12.4,B,HG,[{a:9.3,b:11.9,sill:0,head:2.6}],M.ext));
g.add(glaze(9.3,12.2,11.9,12.4,0,0,2.6));
g.add(wall(5.65,2.0,5.85,6.25,B,HG,[])); g.add(wall(5.65,8.9,5.85,13.9,B,HG,[]));
g.add(wall(5.65,0.2,5.85,2.0,B,HG,[{a:0.5,b:1.9,sill:.9}],M.int));
g.add(wall(5.85,2.0,8.65,2.2,B,HG,[{a:0.3,b:2.65,sill:.9}],M.int)); gl;
g.add(glaze(6.15,2.0,8.5,2.2,0,.9,2.5));
g.add(wall(8.65,2.2,8.85,6.25,B,HG,[])); g.add(wall(8.65,7.9,8.85,12.2,B,HG,[]));
g.add(wall(8.65,2.0,12.5,2.2,B,HG,[{a:9.0,b:10.8,sill:.9},{a:11.4,b:11.9,sill:1.3}],M.int));
g.add(glaze(9.0,2.0,10.8,2.2,0,.9,2.5)); g.add(glaze(11.4,2.0,11.9,2.2,0,1.3,2.5));
g.add(wall(10.9,2.2,11.1,4.16,B,HG,[{a:3.3,b:4.0,sill:0}],M.int));
g.add(wall(10.9,4.0,12.5,4.2,B,HG,[],M.int));
g.add(wall(7.35,10.7,8.65,10.9,B,HG,[],M.int));
g.add(wall(0.2,1.1,4.45,1.3,B,HG,[],M.int)); g.add(wall(4.45,1.1,4.65,2.0,B,HG,[],M.int));
g.add(door(5.85,10.7,7.35,10.9,0,2.4,65,M.doorWood,true));
g.add(door(10.9,3.3,11.1,4.0,0,2.2,80));
for(const w of [[2.6,5.6],[6.4,9.4],[10.2,11.8]])g.add(glaze(12.3,w[0],12.5,w[1],0,.9,2.7));
g.add(glaze(0,1.5,0.2,5.0,0,.9,2.6)); g.add(glaze(5.65,0.5,5.85,1.9,0,.9,2.5));
g.add(wall(0,14.1,0.6,16.0,B,6.6,[],M.ext2,.6)); g.add(wall(8.55,14.1,8.85,16.0,B,6.6,[],M.ext2,.3));
g.add(wall(5.45,14.1,5.85,15.2,B,6.6,[],M.ext2,.4)); g.add(wall(12.3,14.1,12.5,14.6,B,6.6,[],M.ext2,.2));
rfloor(0.2,1.3,5.65,13.9,B,'marble','Living & Dining','69.2',L_nm(),g);
rfloor(5.85,2.2,8.65,10.7,B,'marble','Entry','16.8',L_nm(),g);
rfloor(8.85,2.2,12.3,12.2,B,'wood','Seating Area','34.6',L_nm(),g);
rfloor(10.9,2.2,12.3,4.0,B,'tile','Guest WC','',L_nm(),g);
rfloor(5.85,10.9,12.3,12.2,B,'marble','Entry / Passage','',L_nm(),g);
rfloor(5.85,12.4,12.3,13.9,B,'terr','Veranda','10.2',L_nm(),g);
rfloor(5.85,0.2,12.3,2.0,B,'terr','Courtyard (open to sky)','11.6',L_nm(),g);
g.add(F.rug(2.9,10.4,3.6,4.2)); g.add(F.sofa(2.0,9.2,0,2.6)); g.add(F.sofa(4.5,10.8,Math.PI/2,2.2));
g.add(F.coffee(2.7,10.6)); g.add(F.tv(0.35,10.6,Math.PI/2,1.6)); g.add(F.dining(2.9,5.6,0,2.2,1.05,8));
g.add(F.plant(5.2,13.2,1.1)); g.add(F.plant(0.7,2.0,1.0)); g.add(F.island(2.6,3.5,0,1.9,0.9));
g.add(F.sofa(10.7,7.2,Math.PI/2,2.4)); g.add(F.sofa(9.7,10.6,0,2.2,M.fabricB)); g.add(F.coffee(10.5,8.9));
g.add(F.tv(12.0,8.9,-Math.PI/2,1.5)); g.add(F.rug(10.5,9.0,2.6,3.0,M.rugB)); g.add(F.plant(9.3,3.0,1.0));
g.add(F.console(7.2,3.4,0,1.4)); g.add(F.rug(7.25,8.0,1.8,2.6,M.rugB)); g.add(F.plant(8.2,10.2,.9));
g.add(F.toilet(12.0,2.8,-Math.PI/2)); g.add(F.vanity(11.5,3.8,Math.PI,0.9));
g.add(F.bench(10.9,13.4,Math.PI,1.8)); g.add(F.plant(6.4,13.3,1.0)); g.add(F.plant(11.9,12.9,1.0)); g.add(F.plant(6.3,1.0,1.1));
g.add(flightW(7.3,15.2,7.3,14.1,-0.6,0.6,4,1.7));   // veranda steps (4R x 0.15)
dogleg(g,0,3.6);
g.add(flightW(0.72,12.8,0.72,7.3,0,3.6,21,1.05));    // west straight stair 21R x 0.171
g.add(slopeRail(1.27,12.6,7.4,0,3.5));
}

/* ---------------- FIRST FLOOR ---------------- */
{
const g=LV('F1','First Floor',Z1,4.4),B=Z1;
g.add(slab(0,0,12.5,14.1,B,0.25,[[WELL.x0,WELL.y0,WELL.x1,WELL.y1],[1.3,8.7,5.65,13.9],[0.2,7.3,1.3,8.7]],M.conc));
g.add(slab(8.9,14.0,11.3,15.5,B,0.22,[],M.conc));
g.add(wall(0,0,5.85,0.2,B,H1,[{a:1.4,b:4.4,sill:.9}],M.ext)); g.add(wall(8.65,0,12.5,0.2,B,H1,[{a:9.6,b:11.6,sill:1.3}],M.ext));
g.add(wall(0,0.2,0.2,14.1,B,H1,[{a:1.6,b:6.6,sill:.9},{a:9.0,b:13.4,sill:0,head:7.2}],M.ext));
g.add(glaze(0,1.6,0.2,6.6,B,.9,2.4)); g.add(glaze(0,9.0,0.2,13.4,B,0,7.2));
g.add(wall(12.3,0.2,12.5,14.1,B,H1,[{a:0.6,b:3.2,sill:1.3},{a:4.8,b:7.6,sill:.9},{a:9.4,b:12.4,sill:.9}],M.ext));
g.add(wall(0,13.9,5.65,14.1,B,7.2,[{a:0.4,b:5.3,sill:0,head:7.0}],M.ext)); g.add(glaze(0.4,13.9,5.3,14.1,B,0,7.0));
g.add(wall(5.65,13.9,8.85,14.1,B,H1,[{a:6.44,b:7.94,sill:.9}],M.ext));
g.add(wall(8.65,13.9,12.5,14.1,B,H1,[{a:8.9,b:11.3,sill:0,head:2.5}],M.ext)); g.add(glaze(8.9,13.9,11.3,14.1,B,0,2.5));
g.add(wall(11.3,14.0,11.9,15.5,B,H1,[],M.ext));
g.add(wall(5.65,0.2,5.85,14.1,B,H1,[{a:0.5,b:1.9,sill:.9},{a:6.6,b:7.9,sill:0}],M.int));
g.add(wall(5.85,2.0,8.65,2.2,B,H1,[{a:0.3,b:2.65,sill:.9}],M.int)); g.add(glaze(6.15,2.0,8.5,2.2,B,.9,2.3));
g.add(wall(8.65,0.2,8.85,8.7,B,H1,[{a:0.5,b:1.9,sill:.9},{a:4.4,b:5.3,sill:0}],M.int));
g.add(wall(8.85,4.0,12.5,4.2,B,H1,[{a:9.3,b:10.2,sill:0}],M.int));
g.add(wall(8.85,8.5,10.05,8.7,B,H1,[],M.int));
g.add(wall(5.85,8.5,8.65,8.7,B,H1,[{a:0.95,b:2.45,sill:0,head:2.5}],M.int));
g.add(door(6.8,8.5,8.3,8.7,B,2.5,70,M.doorWood,true)); g.add(door(8.65,4.4,8.85,5.3,B,2.2,80));
g.add(door(9.3,4.0,10.2,4.2,B,2.2,80)); g.add(door(5.65,6.6,5.85,7.9,B,2.3,0,M.doorWhite,true));
for(const w of [[4.8,7.6],[9.4,12.4]])g.add(glaze(12.3,w[0],12.5,w[1],B,.9,2.3));
g.add(glaze(12.3,0.6,12.5,3.2,B,1.3,2.3)); g.add(glaze(1.4,0,4.4,0.2,B,.9,2.3)); g.add(glaze(9.6,0,11.6,0.2,B,1.3,2.3));
g.add(rail(8.9,15.5,11.3,15.5,B,1.05,true)); g.add(rail(8.9,14.1,8.9,15.5,B,1.05,true));
g.add(rail(1.3,8.7,5.65,8.7,B,1.05,true));
rfloor(0.2,0.2,5.65,8.7,B,'wood','Family Room','46.1',L_nm(),g);
rfloor(5.85,6.25,8.65,8.7,B,'wood','Corridor','6.4',L_nm(),g);
rfloor(8.85,0.2,12.3,4.0,B,'tile','Master Bath','13.7',L_nm(),g);
rfloor(8.85,4.2,12.3,8.5,B,'wood','Closet','14.8',L_nm(),g);
rfloor(8.85,8.7,12.3,13.9,B,'wood','Master Bedroom','29.9',L_nm(),g);
rfloor(8.9,14.0,11.3,15.5,B,'terr','Balcony','3.6',L_nm(),g);
g.add(F.sofa(1.7,3.6,Math.PI/2,2.4)); g.add(F.sofa(3.7,5.6,0,2.4,M.fabricB)); g.add(F.coffee(2.8,4.6));
g.add(F.tv(0.35,4.6,Math.PI/2,1.5)); g.add(F.rug(2.8,4.7,3.2,3.4)); g.add(F.plant(5.2,1.0,1.0)); g.add(F.plant(5.2,8.0,.9));
g.add(F.bed(10.6,11.3,Math.PI,1.9,2.15,M.fabricB)); g.add(F.rug(10.6,11.0,2.8,3.2,M.rugA)); g.add(F.tv(9.1,11.2,Math.PI/2,1.4));
g.add(F.plant(12.0,13.3,.9)); g.add(F.wardrobe(12.0,10.2,Math.PI/2,2.0)); g.add(F.bench(10.6,12.7,0,1.4));
g.add(F.vanity(10.4,0.55,0,1.8)); g.add(F.toilet(9.3,0.75,0)); g.add(F.shower(11.8,3.3,.9));
g.add(F.wardrobe(10.5,4.6,0,2.6)); g.add(F.wardrobe(12.0,6.5,Math.PI/2,2.2)); g.add(F.wardrobe(9.2,6.4,-Math.PI/2,2.4));
dogleg(g,B,2.7);
}

/* ---------------- SECOND FLOOR ---------------- */
{
const g=LV('F2','Second Floor',Z2,6.6),B=Z2;
g.add(slab(0,0,12.5,14.0,B,0.25,[[WELL.x0,WELL.y0,WELL.x1,WELL.y1],[5.85,0.2,8.65,2.0]],M.conc));
g.add(slab(4.35,14.0,9.07,15.5,B,0.25,[],M.conc));       // praying room projection
g.add(slab(0.2,14.0,4.35,15.0,B,0.22,[],M.conc)); g.add(slab(8.85,14.0,11.25,15.3,B,0.22,[],M.conc));
g.add(wall(0,0,5.85,0.2,B,H2,[{a:1.2,b:4.4,sill:.9}],M.ext)); g.add(wall(8.65,0,12.5,0.2,B,H2,[{a:9.2,b:11.8,sill:.9}],M.ext));
g.add(wall(0,0.2,0.2,14.0,B,H2,[{a:1.0,b:4.0,sill:.9},{a:7.6,b:10.6,sill:.9},{a:11.2,b:12.4,sill:.9}],M.ext));
g.add(wall(12.3,0.2,12.5,14.0,B,H2,[{a:3.6,b:6.2,sill:.9},{a:9.0,b:12.0,sill:.9}],M.ext));
g.add(wall(0,13.8,5.85,14.0,B,H2,[{a:0.8,b:2.2,sill:0,head:2.5},{a:3.0,b:5.0,sill:.9}],M.ext));
g.add(wall(5.85,15.3,9.07,15.5,B,H2,[{a:6.2,b:8.7,sill:.9}],M.ext)); g.add(wall(5.65,14.0,5.85,15.5,B,H2,[],M.ext));
g.add(wall(8.85,13.8,12.5,14.0,B,H2,[{a:9.9,b:11.3,sill:0,head:2.5}],M.ext)); g.add(wall(8.65,14.0,8.85,15.5,B,H2,[],M.ext));
g.add(wall(3.95,2.0,4.15,8.5,B,H2,[{a:4.38,b:5.2,sill:0}])); g.add(wall(4.15,2.0,5.85,2.2,B,H2,[{a:4.5,b:5.5,sill:0}]));
g.add(wall(5.65,2.0,5.85,14.0,B,H2,[{a:6.72,b:7.54,sill:0},{a:9.14,b:9.76,sill:0}])); 
g.add(wall(4.15,6.59,5.85,6.79,B,H2,[{a:4.68,b:5.5,sill:0}])); g.add(wall(4.15,8.3,5.85,8.5,B,H2,[{a:4.6,b:5.42,sill:0}]));
g.add(wall(3.95,9.8,12.5,10.0,B,H2,[{a:4.23,b:5.05,sill:0},{a:6.84,b:7.66,sill:0}],M.int));
g.add(wall(8.65,2.0,8.85,8.7,B,H2,[{a:6.92,b:7.81,sill:0},{a:0.5,b:1.9,sill:.9}]));
g.add(wall(5.85,2.0,8.65,2.2,B,H2,[{a:0.3,b:2.65,sill:.9}]));
g.add(wall(8.85,8.5,12.5,8.7,B,H2,[],M.int)); g.add(wall(10.4,0.2,10.6,3.43,B,H2,[{a:2.37,b:3.19,sill:0},{a:0.5,b:1.9,sill:.9}]));
g.add(wall(10.4,3.23,12.5,3.43,B,H2,[])); g.add(wall(10.4,12.1,10.6,14.0,B,H2,[{a:12.27,b:13.09,sill:0}]));
g.add(wall(10.6,11.9,12.5,12.1,B,H2,[])); g.add(wall(8.85,2.0,10.4,2.2,B,H2,[{a:0.3,b:1.4,sill:.9}]));
for(const d of [[8.65,6.92,8.85,7.81],[3.95,4.38,4.15,5.2],[10.4,2.37,10.6,3.19],[10.4,12.27,10.6,13.09],[5.85,6.84,7.66,10.0],[5.85,9.14,8.65,9.76]...[]]){}
const dr=(x0,y0,x1,y1,a)=>g.add(door(x0,y0,x1,y1,B,2.2,a));
dr(8.65,6.92,8.85,7.81,80); dr(3.95,4.38,4.15,5.2,80); dr(10.4,2.37,10.6,3.19,80); dr(10.4,12.27,10.6,13.09,80);
dr(6.84,9.8,7.66,10.0,75); dr(4.23,9.8,5.05,10.0,75); dr(5.65,6.72,5.85,7.54,80); dr(5.65,9.14,5.85,9.76,80); dr(4.6,8.3,5.42,8.5,75);
for(const w of [[3.6,6.2],[9.0,12.0]])g.add(glaze(12.3,w[0],12.5,w[1],B,.9,2.4));
g.add(glaze(0,1.0,0.2,4.0,B,.9,2.4)); g.add(glaze(0,7.6,0.2,10.6,B,.9,2.4)); g.add(glaze(0,11.2,0.2,12.4,B,.9,2.4));
g.add(glaze(1.2,0,4.4,0.2,B,.9,2.4)); g.add(glaze(9.2,0,11.8,0.2,B,.9,2.4)); g.add(glaze(6.2,15.3,8.7,15.5,B,.9,2.4));
g.add(glaze(3.0,13.8,5.0,14.0,B,.9,2.4)); g.add(glaze(6.15,2.0,8.5,2.2,B,.9,2.3));
g.add(rail(0.2,15.0,4.35,15.0,B,1.05,true)); g.add(rail(4.35,15.0,4.35,14.0,B,1.05,true)); g.add(rail(0.2,14.0,0.2,15.0,B,1.05,true));
g.add(rail(8.85,15.3,11.25,15.3,B,1.05,true)); g.add(rail(11.25,14.0,11.25,15.3,B,1.05,true));
rfloor(0.2,0.2,5.65,6.59,B,'wood','Bedroom 1','30.5',L_nm(),g);
rfloor(4.15,2.0,5.65,5.2,B,'tile','Shower 1','4.8',L_nm(),g);
rfloor(4.15,6.79,5.65,8.3,B,'wood','Closet niche','',L_nm(),g);
rfloor(0.2,8.5,5.65,12.7,B,'wood','Office','22.5',L_nm(),g);
rfloor(4.15,10.0,5.65,13.8,B,'tile','Shower (Office)','6.0',L_nm(),g);
rfloor(5.85,6.25,8.65,9.8,B,'wood','Corridor','9.9',L_nm(),g);
rfloor(5.85,10.0,8.85,15.3,B,'tile','Praying Room','15.5',L_nm(),g);
rfloor(8.85,2.2,12.3,8.5,B,'wood','Bedroom 2','17.4',L_nm(),g);
rfloor(10.6,0.2,12.3,3.23,B,'tile','Shower 2','5.2',L_nm(),g);
rfloor(8.85,8.7,12.3,13.8,B,'wood','Bedroom 3','16.0',L_nm(),g);
rfloor(10.6,12.1,12.3,13.8,B,'tile','Shower 3','3.1',L_nm(),g);
rfloor(0.2,14.0,4.35,15.0,B,'terr','Balcony (Office)','8.6',L_nm(),g);
rfloor(8.85,14.0,11.25,15.3,B,'terr','Balcony (Bed 3)','3.1',L_nm(),g);
g.add(F.bed(4.1,1.9,0,1.7,2.1,M.fabricA)); g.add(F.wardrobe(1.9,6.3,Math.PI,2.4)); g.add(F.rug(3.8,4.2,2.6,2.6,M.rugB));
g.add(F.bed(10.5,3.9,0,1.6,2.0,M.fabricB)); g.add(F.wardrobe(9.9,8.2,Math.PI,1.8)); g.add(F.rug(10.6,6.2,2.6,2.2,M.rugA));
g.add(F.bed(10.6,11.6,Math.PI,1.5,2.0,M.fabricA)); g.add(F.wardrobe(9.6,13.5,Math.PI,1.6));
g.add(F.desk(1.7,11.4,0)); g.add(F.shelf(5.2,10.6,-Math.PI/2,2.2)); g.add(F.rug(2.8,10.2,2.6,2.2,M.rugB)); g.add(F.plant(5.1,12.3,.9));
g.add(F.shower(0.95,1.0,.9)); g.add(F.toilet(1.7,4.6,Math.PI));
g.add(F.shower(11.8,0.95,.9)); g.add(F.toilet(11.9,2.6,-Math.PI/2));
g.add(F.shower(11.8,12.95,.9)); g.add(F.toilet(11.0,13.5,0));
g.add(F.shower(5.2,13.2,.9)); g.add(F.toilet(4.5,12.9,Math.PI/2));
g.add(F.prayer(7.3,12.6,Math.PI)); g.add(F.rug(7.3,12.4,2.2,2.6,M.rugA));
dogleg(g,B,3.0);
}

/* ---------------- ROOF + TERRACE (mislabeled plan) ---------------- */
{
const g=LV('R','Roof + Terrace',ZR,8.8),B=ZR;
g.add(slab(0,0,12.5,14.0,B,0.25,[[WELL.x0,WELL.y0,WELL.x1,WELL.y1]],M.conc));
g.add(wall(0,0,5.85,0.2,B,H2,[],M.ext)); g.add(wall(8.65,0,12.5,0.2,B,H2,[],M.ext));
g.add(wall(0,0.2,0.2,8.5,B,H2,[],M.ext)); g.add(wall(12.3,0.2,12.5,8.5,B,H2,[{a:3.2,b:6.6,sill:.9}],M.ext));
g.add(wall(5.65,0.2,5.85,2.0,B,H2,[{a:0.5,b:1.9,sill:.9}],M.ext));
g.add(wall(5.85,2.0,8.65,2.2,B,2.9,[{a:0.3,b:2.65,sill:.9}],M.ext)); g.add(wall(5.65,2.0,5.85,6.6,B,2.9,[]));
g.add(wall(8.65,2.0,8.85,6.6,B,2.9,[]));
g.add(wall(8.65,0.2,8.85,2.0,B,H2,[{a:0.5,b:1.9,sill:.9}],M.ext));
g.add(wall(8.85,2.6,12.5,2.8,B,H2,[{a:9.0,b:10.4,sill:0}],M.ext));
g.add(wall(0.2,8.3,5.65,8.5,B,H2,[{a:0.4,b:3.2,sill:.9}],M.ext));
g.add(wall(3.4,2.8,5.65,3.0,B,H2,[{a:4.4,b:5.4,sill:0}],M.int)); g.add(wall(3.3,3.0,3.4,7.0,B,H2,[],M.int));
g.add(wall(3.28,7.0,5.65,7.2,B,H2,[],M.int));
g.add(wall(5.65,6.6,5.85,8.3,B,H2,[{a:6.9,b:7.8,sill:0}],M.int));
g.add(door(5.65,6.9,5.85,7.8,B,2.2,70)); g.add(door(8.85,9.0,10.4,2.8,B,2.2,0));
g.add(glaze(5.95,2.0,8.55,2.2,B,.9,2.7)); g.add(glaze(5.65,0.5,5.85,1.9,B,.9,2.5)); g.add(glaze(8.65,0.5,8.85,1.9,B,.9,2.5));
g.add(glaze(12.3,3.2,12.5,6.6,B,.9,2.5)); g.add(glaze(0.4,8.3,3.2,8.5,B,.9,2.5));
// parapets
g.add(wall(0,13.8,5.45,14.0,B,1.05,[],M.ext2)); g.add(wall(8.86,13.8,12.5,14.0,B,1.05,[],M.ext2));
g.add(wall(5.65,14.0,5.85,15.2,B,1.05,[],M.ext2,.2)); g.add(wall(8.65,14.0,8.85,15.0,B,1.05,[],M.ext2));
g.add(wall(11.25,14.0,11.85,16.0,B,1.05,[],M.ext2,.6)); g.add(wall(4.35,15.3,11.25,15.5,B,1.05,[],M.ext2));
g.add(wall(0.4,14.66,3.95,14.86,B,1.05,[],M.ext2)); g.add(wall(0,14.0,0.4,15.0,B,1.05,[],M.ext2));
g.add(wall(3.95,14.2,4.35,15.5,B,1.05,[],M.ext2,.4));
g.add(wall(0,8.5,0.2,13.8,B,1.05,[],M.ext2)); g.add(wall(12.3,8.5,12.5,13.8,B,1.05,[],M.ext2));
g.add(rail(5.85,6.6,8.65,6.6,B,1.05,true));
rfloor(0.2,0.2,5.65,8.3,B,'terr','Spa & Gym','44.1',L_nm(),g);
rfloor(3.4,3.0,5.65,7.0,B,'tile','WC / Shower','',L_nm(),g);
rfloor(8.85,0.2,12.3,2.6,B,'tile','Kitchen','8.3',L_nm(),g);
rfloor(8.85,2.8,12.3,8.5,B,'wood','Bar','19.3',L_nm(),g);
rfloor(0.2,8.5,12.3,13.8,B,'terr','Terrace','64.2',L_nm(),g);
g.add(F.jacuzzi(4.3,1.6,1.0)); for(let i=0;i<4;i++)g.add(F.lounger(0.85+i*1.15,4.4,Math.PI/2));
g.add(F.shower(4.6,3.7,.9)); g.add(F.toilet(5.2,6.4,Math.PI/2)); g.add(F.shelf(3.6,5.0,-Math.PI/2,2.4));
g.add(bx(.9,.35,1.9,M.black,4.6,0,6.0)); g.add(bx(.7,.12,1.6,M.fabricB,4.6,.35,7.2));
g.add(F.counter(8.95,0.3,12.2,0.85)); g.add(F.sinkIn(10.4,0.55)); g.add(F.cook(11.3,0.55)); g.add(F.island(10.6,1.9,0,1.8,.8));
g.add(F.barC(10.6,4.0,0,2.6)); for(const x of [9.6,10.4,11.2,12.0])g.add(F.stool(x,3.3));
g.add(F.tv(12.15,5.2,-Math.PI/2,1.4)); g.add(F.sofa(9.6,6.8,0,2.0,M.fabC)); g.add(F.shelf(9.1,7.9,Math.PI,1.8));
g.add(F.dining(2.8,10.6,0,2.2,1.0,6)); g.add(F.sofa(2.6,13.0,Math.PI,2.4,M.fabricB)); g.add(F.coffee(2.6,12.2));
g.add(F.rug(2.6,12.4,3.4,2.2,M.rugB)); g.add(F.plant(0.8,13.2,1.1)); g.add(F.plant(5.3,9.2,1.0)); g.add(F.plant(8.3,13.3,1.0));
g.add(F.lounger(7.4,11.2,Math.PI/2)); g.add(F.lounger(7.4,12.6,Math.PI/2));
{const y=B+2.5;for(const [x,z] of [[0.7,9.3],[4.9,9.3],[0.7,12.7],[4.9,12.7]])g.add(bx(.12,2.5,.12,M.woodD,x,B,z));
 for(let i=0;i<6;i++)g.add(bx(4.5,.08,.12,M.woodD,2.8,y,9.3+i*.68));}
dogleg(g,B,0.01);
LEVELS[LEVELS.length-1].g.children.pop();
}
