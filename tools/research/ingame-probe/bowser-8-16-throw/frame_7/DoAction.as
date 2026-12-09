stop();
_root.Invincible = false;
_root.Metal = false;
_root.Invisible = false;
_root.PowerTimer = 0;
_root.CharLives = 4;
_root.bgsong.stop();
_root.PauseGame = false;
_root.playpause = false;
trace("TEST: jumping to 8-16 (grab and throw)");
_root.testtick = 0;
_root.File = "A";
_root.LoadFile();
_root.CurrentPlayer = "Mario";
_root.PlayingLevelDesigner = false;
_root.Fluddpow = "";
_root.CharHP = 8;
gotoAndStop("Courseframe");
StartChar("8-16",0,-250,0,-350,100,"Mario","","Fromwhite");
_root.realKeySPACE = _root.KeySPACE;
_root.KeySPACE = function()
{
   if(_root.testtick >= 190 && _root.testtick <= 192)
   {
      return true;
   }
   return _root.realKeySPACE();
};
onEnterFrame = function()
{
   CharCode();
   _root.testtick++;
   var B = _root.Course.FrontGFX.Bowser;
   var C = _root.Course.Char;
   if(_root.testtick == 120)
   {
      trace("TEST grab: Mario at (" + Math.round(C._x) + "," + Math.round(C._y) + ") Bowser at (" + Math.round(B._x) + "," + Math.round(B._y) + ") Bowser.attack=" + B.attack + "/" + B.attackFrame);
      C.attack = true;
      C.attackFrame = "JumpSpin";
      B.attack = true;
      B.attackFrame = "spin";
      C._x = _root.Course.FrontGFX._x + B._x + B._xscale / 100 * (B.wide / 2);
      C._y = _root.Course.FrontGFX._y + B._y;
   }
   if(_root.testtick >= 118 && _root.testtick <= 420 && (_root.testtick <= 126 || _root.testtick % 8 == 0 || (_root.testtick >= 188 && _root.testtick <= 215)))
   {
      trace("TEST t=" + _root.testtick + " C.attack=" + C.attack + "/" + C.attackFrame + " charClip=" + C.charClip._currentframe + " spin=" + C.charClip.frame._currentframe + " throwcount=" + C.charClip.frame.throwcount + " C=(" + Math.round(C._x) + "," + Math.round(C._y) + ") air=" + C.air + " | B " + B.attack + "/" + B.attackFrame + " HP=" + B.HP + " gb=" + B.gettingbackoncourse + " air=" + B.air + " B=(" + Math.round(B._x) + "," + Math.round(B._y) + ") v=(" + Math.round(B.xspeed) + "," + Math.round(B.yspeed) + ")");
   }
};
