<?php
// Meeting point for races between friends. It only passes short messages between the players of one race: first so their
// computers can find each other, and afterwards only for players whose network does not allow a direct connection.
// Nothing is kept: a race lives in one temporary file, removed when everybody has left or after ten quiet minutes.
header('Content-Type: application/json');header('Cache-Control: no-store');header('X-Content-Type-Options: nosniff');
function out($d,$c=200){http_response_code($c);echo json_encode($d,JSON_UNESCAPED_SLASHES);exit;}
if($_SERVER['REQUEST_METHOD']!=='POST')out(['ok'=>1]);
$o=$_SERVER['HTTP_ORIGIN']??'';if($o!==''&&parse_url($o,PHP_URL_HOST)!==explode(':',$_SERVER['HTTP_HOST']??'')[0])out(['e'=>'origin'],403);
$raw=file_get_contents('php://input',false,null,0,70000);if(strlen($raw)>65000)out(['e'=>'size'],413);
$q=json_decode($raw,true,12);if(!is_array($q))out(['e'=>'bad'],400);
$dir=sys_get_temp_dir().'/veloce-'.substr(md5(__DIR__),0,10);if(!is_dir($dir))@mkdir($dir,0700,true);
$now=microtime(true);const AZ='ABCDEFGHJKMNPQRSTUVWXYZ23456789';
function word($n){$s='';for($i=0;$i<$n;$i++)$s.=AZ[random_int(0,strlen(AZ)-1)];return $s;}
function str($v,$n){return is_string($v)?mb_substr(trim(preg_replace('/[\x00-\x1f<>&"\x{200b}-\x{200f}\x{202a}-\x{202e}]+/u','',$v)??''),0,$n):'';}
// how often one address may open or look up races
function gate($dir,$k,$max){$f=$dir.'/l-'.md5($k.($_SERVER['REMOTE_ADDR']??'')).'.txt';$h=@fopen($f,'c+');if(!$h)return;flock($h,LOCK_EX);$a=explode(' ',stream_get_contents($h).' 0');$m=intdiv(time(),60);$n=((int)$a[0]===$m?(int)$a[1]:0)+1;ftruncate($h,0);rewind($h);fwrite($h,"$m $n");fclose($h);if($n>$max)out(['e'=>'busy'],429);}
// opens a race file, lets $fn change it, and writes it back while no one else can
function room($dir,$code,$fn){if(!is_string($code)||!preg_match('/^[A-Z2-9]{5}$/',$code))out(['e'=>'none'],404);$p="$dir/r-$code.json";if(!is_file($p))out(['e'=>'none'],404);$h=@fopen($p,'r+');if(!$h)out(['e'=>'none'],404);flock($h,LOCK_EX);$r=json_decode(stream_get_contents($h),true);if(!is_array($r)){fclose($h);out(['e'=>'none'],404);}
  $res=$fn($r);if($r===null){@unlink($p);fclose($h);out($res);}$s=json_encode($r,JSON_UNESCAPED_SLASHES);ftruncate($h,0);rewind($h);fwrite($h,$s);fflush($h);fclose($h);out($res,isset($res['e'])?409:200);}
function who(&$r,$q){$i=(string)($q['id']??'');return isset($r['p'][$i])&&is_string($q['key']??null)&&hash_equals($r['p'][$i]['k'],$q['key'])?$i:null;}
$a=$q['a']??'';
if($a==='new'){gate($dir,'n',40);if(random_int(0,3)===0)foreach(glob("$dir/*") as $f)if(@filemtime($f)<$now-600)@unlink($f);if(count(glob("$dir/r-*"))>400)out(['e'=>'busy'],429);
  $key=word(20);for($i=0;$i<20;$i++){$code=word(5);$h=@fopen("$dir/r-$code.json",'x');if($h){fwrite($h,json_encode(['v'=>str($q['v']??'',12),'n'=>1,'p'=>['1'=>['k'=>$key,'t'=>$now,'b'=>[]]]]));fclose($h);out(['code'=>$code,'id'=>'1','key'=>$key]);}}out(['e'=>'busy'],503);}
if($a==='join'){gate($dir,'j',120);room($dir,$q['code']??'',function(&$r)use($q,$now){foreach($r['p'] as $i=>$p)if($p['t']<$now-90)unset($r['p'][$i]);
  if(!isset($r['p']['1'])){$r=null;return ['e'=>'none'];}if($r['v']!==str($q['v']??'',12))return ['e'=>'version'];if(count($r['p'])>=8)return ['e'=>'full'];$i=(string)++$r['n'];$k=word(20);$r['p'][$i]=['k'=>$k,'t'=>$now,'b'=>[]];return ['id'=>$i,'key'=>$k];});}
if($a==='x')room($dir,$q['code']??'',function(&$r)use($q,$now){$i=who($r,$q);if($i===null)return ['e'=>'out'];
  foreach(array_slice(is_array($q['out']??null)?$q['out']:[],0,60) as $m){$to=(string)($m[0]??'');if(!isset($r['p'][$to])||($i!=='1'&&$to!=='1')||!is_array($m[1]??null))continue;$fast=!empty($m[2]);$b=&$r['p'][$to]['b'];
    // of quick position reports only the newest from each player is worth keeping
    if($fast)$b=array_values(array_filter($b,fn($e)=>empty($e[2])||$e[0]!==$i||($e[1]['k']??'')!==($m[1]['k']??'')));$b[]=[$i,$m[1],$fast?1:0];if(count($b)>120||strlen(json_encode($b))>200000)$b=array_slice($b,-40);unset($b);}
  $in=$r['p'][$i]['b'];$r['p'][$i]['b']=[];$r['p'][$i]['t']=$now;return ['in'=>$in,'host'=>isset($r['p']['1'])&&$r['p']['1']['t']>$now-90];});
if($a==='leave')room($dir,$q['code']??'',function(&$r)use($q){$i=who($r,$q);if($i===null)return ['ok'=>1];unset($r['p'][$i]);if($i==='1'||!$r['p']){$r=null;return ['ok'=>1];}$r['p']['1']['b'][]=[$i,['k'=>'bye'],0];return ['ok'=>1];});
out(['e'=>'bad'],400);
