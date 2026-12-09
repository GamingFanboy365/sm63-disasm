stop();
_root.bgsong.stop();
_root.PauseGame = false;
_root.playpause = false;
trace("TEST: swim1/swim2 child sprites 1144/1149");
_root.testtick = 0;
_root.File = "A";
_root.LoadFile();
_root.CurrentPlayer = "Mario";
_root.PlayingLevelDesigner = false;
_root.CharHP = 8;
gotoAndStop("Courseframe");
StartChar("1-1",0,0,0,0,100,"Mario","","Fromwhite");
// From t=110 the engine is no longer called (Mario frozen), the charClip is put on a swim
// label, and its 2-frame children with an onEnterFrame are reported a few frames later.
_root.createEmptyMovieClip("probewatch",1048000);
_root.probewatch.onEnterFrame = function()
{
   _root.testtick++;
   var t = _root.testtick;
   var c = _root.Course.Char.charClip;
   if(t == 110)
   {
      c.gotoAndStop("swim1");
   }
   if(t == 140)
   {
      c.gotoAndStop("swim2");
   }
   if(t == 115 || t == 145)
   {
      var s = "";
      var k;
      for(k in c)
      {
         if(c[k]._totalframes == 2 && typeof(c[k].onEnterFrame) == "function")
         {
            s += " " + c[k] + " frame=" + c[k]._currentframe + " parent=" + c[k]._parent + " parent.yspeed=" + c[k]._parent.yspeed;
         }
      }
      trace("TEST t=" + t + " charClip frame " + c._currentframe + ":" + s + " | Char.yspeed=" + _root.Course.Char.yspeed);
   }
};
onEnterFrame = function()
{
   if(_root.testtick < 110)
   {
      CharCode();
   }
};
