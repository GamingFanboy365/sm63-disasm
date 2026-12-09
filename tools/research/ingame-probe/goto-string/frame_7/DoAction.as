stop();
_root.bgsong.stop();
_root.PauseGame = false;
_root.playpause = false;
trace("TEST: gotoAndStop with a numeric string on Mario's charClip");
_root.testtick = 0;
_root.File = "A";
_root.LoadFile();
_root.CurrentPlayer = "Mario";
_root.PlayingLevelDesigner = false;
_root.CharHP = 8;
gotoAndStop("Courseframe");
StartChar("1-1",0,0,0,0,100,"Mario","","Fromwhite");
_root.createEmptyMovieClip("probewatch",1048000);
_root.probewatch.onEnterFrame = function()
{
   _root.testtick++;
   if(_root.testtick == 120)
   {
      var c = _root.Course.Char.charClip;
      var a = "";
      c.gotoAndStop(5);
      a += " goto(5)->" + c._currentframe;
      c.gotoAndStop("1");
      a += " goto(\"1\")->" + c._currentframe;
      c.gotoAndStop(5);
      c.gotoAndStop("3");
      a += " goto(5),goto(\"3\")->" + c._currentframe;
      c.gotoAndStop(5);
      c.gotoAndStop("nosuchlabel");
      a += " goto(5),goto(\"nosuchlabel\")->" + c._currentframe;
      c.gotoAndStop(5);
      c.gotoAndStop(" 3");
      a += " goto(5),goto(\" 3\")->" + c._currentframe;
      trace("TEST charClip totalframes=" + c._totalframes + a);
   }
};
onEnterFrame = function()
{
   CharCode();
};
