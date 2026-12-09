stop();
_root.Invincible = false;
_root.Metal = false;
_root.Invisible = false;
_root.PowerTimer = 0;
_root.CharLives = 4;
_root.bgsong.stop();
_root.PauseGame = false;
_root.playpause = false;
trace("TEST: jumping to 8-16");
_root.testtick = 0;
_root.File = "A";
_root.LoadFile();
_root.CurrentPlayer = "Mario";
_root.PlayingLevelDesigner = false;
_root.Fluddpow = "";
_root.CharHP = 8;
gotoAndStop("Courseframe");
StartChar("8-16",0,-250,0,-350,100,"Mario","","Fromwhite");
onEnterFrame = function()
{
   CharCode();
   _root.testtick++;
   var B = _root.Course.FrontGFX.Bowser;
   if(B.gettingbackoncourse != _root.lastgb || B.air != _root.lastair || B._currentframe != _root.lastbf || B.HP != _root.lasthp || _root.testtick % 64 == 0)
   {
      trace("TEST t=" + _root.testtick + " bowserFrame=" + B._currentframe + " HP=" + B.HP + " air=" + B.air + " gettingbackoncourse=" + B.gettingbackoncourse + " x=" + Math.round(B._x) + " y=" + Math.round(B._y) + " attack=" + B.attack + "/" + B.attackFrame + " yspeed=" + Math.round(B.yspeed * 10) / 10);
      _root.lastgb = B.gettingbackoncourse;
      _root.lastair = B.air;
      _root.lastbf = B._currentframe;
      _root.lasthp = B.HP;
   }
};
