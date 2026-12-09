stop();
_root.Invincible = false;
_root.Metal = false;
_root.Invisible = false;
_root.PowerTimer = 0;
_root.CharLives = 4;
_root.bgsong.stop();
_root.PauseGame = false;
_root.playpause = false;
trace("TEST: 1-1 player checks (Char.count; holding Up through landings)");
_root.testtick = 0;
_root.File = "A";
_root.LoadFile();
_root.CurrentPlayer = "Mario";
_root.PlayingLevelDesigner = false;
_root.Fluddpow = "";
_root.CharHP = 8;
gotoAndStop("Courseframe");
StartChar("1-1",0,0,0,0,100,"Mario","","Fromwhite");
// Input (key wrappers replaced): phase 1 t=100-299 hold Right only (walk; watch Char.count);
// phase 2 t=300-499 hold Right + Up continuously (does the combo chain while Up stays held?);
// phase 3 t=500-700 hold Right, tap Up for 2 ticks every 24 ticks.
_root.KeyRIGHT = function() { return _root.testtick >= 100 && _root.testtick < 700; };
_root.KeyUP = function()
{
   var t = _root.testtick;
   return t >= 300 && t < 500 || t >= 500 && t < 700 && t % 24 < 2;
};
_root.KeyLEFT = function() { return false; };
_root.KeyDOWN = function() { return false; };
_root.KeyZ = function() { return false; };
_root.KeySPACE = function() { return false; };
_root.createEmptyMovieClip("probewatch",1048000);
_root.probewatch.onEnterFrame = function()
{
   _root.testtick++;
   var t = _root.testtick;
   var C = _root.Course.Char;
   _root.CharHP = 8;
   var sig = C.attack + "/" + C.attackFrame + " air=" + C.air + " doublejump=" + C.doublejump;
   if(t >= 95 && t <= 700 && (sig != _root.lastsig || t % 25 == 0))
   {
      trace("TEST t=" + t + " " + sig + " count=" + C.count + " (" + typeof(C.count) + ") rot=" + Math.round(C._rotation) + " x=" + Math.round(C._x) + " y=" + Math.round(C._y) + " ys=" + Math.round(C.yspeed * 10) / 10);
      _root.lastsig = sig;
   }
};
onEnterFrame = function()
{
   CharCode();
};
