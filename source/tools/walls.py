# Wall materials from Poly Haven scans (CC0). Each photo is evened out so buildings can carry their own colour; relief goes in a second strip.
import cv2,numpy as np,sys
I='/home/claude/work/walls/'
SET={'tlv':['plastered_wall','plastered_wall_04','white_stucco_02','stone_tile_wall','sandstone_blocks_08','concrete_wall_007','cracked_concrete_wall','concrete_slab_wall'],
 'ama':['plastered_wall','plastered_wall_04','grey_plaster_03','plaster_stone_wall_01','plaster_stone_wall_02','damaged_plaster','cracked_concrete_wall','white_sandstone_blocks_02'],
 'tyo':['plastered_wall_04','concrete_slab_wall','concrete_wall_007','rectangular_facade_tiles','concrete_tile_facade','exterior_wall_cladding_02','exterior_wall_cladding','stone_tile_wall']}
def col(n):
    a=(cv2.imread(I+n+'_d.jpg').astype(np.float32)/255)**2.2;a=cv2.resize(a,(1024,1024));m=a.mean((0,1));hue=m/m.mean();lum=a.mean()
    # keep half of the photo's own hue, bring the average to a fixed level
    a=a/lum*.36;a=a/(hue**.65);q=np.percentile(a,99.7);a=np.minimum(a,1.);return (np.clip(a,0,1)**(1/2.2)*255+.5).astype(np.uint8)
def nor(n):return cv2.resize(cv2.imread(I+n+'_n.jpg'),(512,512),interpolation=cv2.INTER_AREA)
for k,L in SET.items():
    cv2.imwrite(f'/home/claude/work/tex/wall_{k}.png',np.vstack([col(n) for n in L]));cv2.imwrite(f'/home/claude/work/tex/walln_{k}.png',np.vstack([nor(n) for n in L]))
