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
$a=$q['a']??'';$v=str($q['v']??'',12);
const SEATS=8;
function fresh($dir,$v,$pub,$now){$key=word(20);for($i=0;$i<20;$i++){$code=word(5);$h=@fopen("$dir/r-$code.json",'x');if($h){fwrite($h,json_encode(['v'=>$v,'n'=>1,'h'=>'1','pub'=>$pub,'p'=>['1'=>['k'=>$key,'t'=>$now,'b'=>[]]]]));fclose($h);return ['code'=>$code,'id'=>'1','key'=>$key,'h'=>'1'];}}out(['e'=>'busy'],503);}
function tidy($dir,$now){foreach(glob("$dir/*") as $f)if(@filemtime($f)<$now-600)@unlink($f);if(count(glob("$dir/r-*"))>400)out(['e'=>'busy'],429);}
function alive(&$r,$now){foreach($r['p'] as $i=>$p)if($p['t']<$now-40)unset($r['p'][$i]);}
// open races with someone in charge who was heard from just now: code => players
function openings($dir,$v,$now,$not){$l=[];foreach(glob("$dir/r-*.json") as $f){if(@filemtime($f)<$now-20)continue;$r=json_decode((string)@file_get_contents($f),true);if(!is_array($r)||empty($r['pub'])||$r['v']!==$v)continue;$c=substr(basename($f),2,5);if($c===$not)continue;alive($r,$now);$h=$r['p'][$r['h']]??null;if($h&&$h['t']>$now-12)$l[$c]=count($r['p']);}arsort($l);return $l;}
$enter=function(&$r)use($v,$now){alive($r,$now);if($r['v']!==$v)return ['e'=>'version'];if(!$r['p']){$r=null;return ['e'=>'none'];}if(!isset($r['p'][$r['h']]))return ['e'=>'soon'];if(count($r['p'])>=SEATS)return ['e'=>'full'];$i=(string)++$r['n'];$k=word(20);$r['p'][$i]=['k'=>$k,'t'=>$now,'b'=>[]];return ['id'=>$i,'key'=>$k,'h'=>$r['h']];};
if($a==='new'){gate($dir,'n',40);if(random_int(0,3)===0)tidy($dir,$now);out(fresh($dir,$v,0,$now));}
if($a==='join'){gate($dir,'j',120);room($dir,$q['code']??'',$enter);}
// the open race: the fullest one that still has a place, or a new one. One at a time, so two people arriving together end up together.
if($a==='pub'){gate($dir,'p',60);$g=@fopen("$dir/pub.lock",'c');if($g)flock($g,LOCK_EX);if(random_int(0,3)===0)tidy($dir,$now);
  foreach(openings($dir,$v,$now,$q['not']??'') as $c=>$n){if($n>=SEATS)continue;$p="$dir/r-$c.json";$h=@fopen($p,'r+');if(!$h)continue;flock($h,LOCK_EX);$r=json_decode(stream_get_contents($h),true);if(!is_array($r)){fclose($h);continue;}$x=$enter($r);if(isset($x['e'])){fclose($h);continue;}$s=json_encode($r,JSON_UNESCAPED_SLASHES);ftruncate($h,0);rewind($h);fwrite($h,$s);fflush($h);fclose($h);out(['code'=>(string)$c]+$x);}
  out(fresh($dir,$v,1,$now));}
if($a==='look'){gate($dir,'k',120);$l=openings($dir,$v,$now,$q['not']??'');out(['on'=>array_sum($l),'free'=>count(array_filter($l,fn($n)=>$n<SEATS))]);}
if($a==='x')room($dir,$q['code']??'',function(&$r)use($q,$now){$i=who($r,$q);if($i===null)return ['e'=>'out'];
  foreach(array_slice(is_array($q['out']??null)?$q['out']:[],0,60) as $m){$to=(string)($m[0]??'');if(!isset($r['p'][$to])||($i!==$r['h']&&$to!==$r['h'])||!is_array($m[1]??null))continue;$fast=!empty($m[2]);$b=&$r['p'][$to]['b'];
    // of quick position reports only the newest from each player is worth keeping
    if($fast)$b=array_values(array_filter($b,fn($e)=>empty($e[2])||$e[0]!==$i||($e[1]['k']??'')!==($m[1]['k']??'')));$b[]=[$i,$m[1],$fast?1:0];if(count($b)>120||strlen(json_encode($b))>200000)$b=array_slice($b,-40);unset($b);}
  $in=$r['p'][$i]['b'];$r['p'][$i]['b']=[];$r['p'][$i]['t']=$now;return ['in'=>$in,'h'=>$r['h']];});
// the player whose computer ran the race cannot be reached: the first to say so takes over, unless the server still hears from them
if($a==='next')room($dir,$q['code']??'',function(&$r)use($q,$now){$i=who($r,$q);if($i===null)return ['e'=>'out'];$r['p'][$i]['t']=$now;$l=(string)($q['lost']??'');
  if($r['h']!==$l&&isset($r['p'][$r['h']]))return ['h'=>$r['h']];if(isset($r['p'][$l])&&$l!==$i&&$r['p'][$l]['t']>$now-10)return ['h'=>$l,'alive'=>1];unset($r['p'][$l]);$r['h']=$i;return ['h'=>$i];});
if($a==='leave')room($dir,$q['code']??'',function(&$r)use($q){$i=who($r,$q);if($i===null)return ['ok'=>1];unset($r['p'][$i]);if(!$r['p']){$r=null;return ['ok'=>1];}if($i===$r['h']){$r['h']='';return ['ok'=>1];}if(isset($r['p'][$r['h']]))$r['p'][$r['h']]['b'][]=[$i,['k'=>'bye'],0];return ['ok'=>1];});
out(['e'=>'bad'],400);
