stop();
_root.bgsong.stop();
_root.PauseGame = false;
_root.playpause = false;
trace("TEST: do Flying Koopas move? (1-3)");
_root.testtick = 0;
_root.File = "A";
_root.LoadFile();
_root.CurrentPlayer = "Mario";
_root.PlayingLevelDesigner = false;
_root.CharHP = 8;
gotoAndStop("Courseframe");
StartChar("1-3",0,0,0,0,100,"Mario","","Fromwhite");
// Every 16 frames, report up to 3 State=="Flying" Koopas: clip position, clip frame, and the
// global centre of their body hit-box (catches movement by an animated child as well).
_root.createEmptyMovieClip("probewatch",1048000);
_root.probewatch.onEnterFrame = function()
{
   _root.testtick++;
   var t = _root.testtick;
   _root.CharHP = 8;
   if(t == 100)
   {
      // pick the first Flying Koopa and put Mario 120 px left of it (enemies only run their AI
      // within 600 px of the camera)
      var Ls = [_root.Course.BackGFX, _root.Course.FrontGFX];
      var j = 0;
      while(j < 2 && _root.fk == undefined)
      {
         var kk;
         for(kk in Ls[j])
         {
            if(Ls[j][kk].State == "Flying" && Ls[j][kk].clip._totalframes == 4 && _root.fk == undefined)
            {
               _root.fk = Ls[j][kk];
            }
         }
         j++;
      }
      var C = _root.Course.Char;
      C._x = _root.fk._parent._x + _root.fk._x - 120;
      C._y = _root.fk._parent._y + _root.fk._y;
      C.xspeed = 0;
      C.yspeed = 0;
      trace("TEST t=100 tracking " + _root.fk + "; Mario moved next to it");
   }
   if(t > 100 && t <= 400 && t % 8 == 0)
   {
      var f = _root.fk;
      var bb = f.body.getBounds(_root);
      trace("TEST t=" + t + " " + f._name + " _x=" + Math.round(f._x * 10) / 10 + " _y=" + Math.round(f._y * 10) / 10 + " State=" + f.State + " clip=" + f.clip._currentframe + " body=(" + Math.round((bb.xMin + bb.xMax) / 2) + "," + Math.round((bb.yMin + bb.yMax) / 2) + ") xspeed=" + Math.round(f.xspeed * 100) / 100 + " camdist=" + Math.round(Math.abs(_root.currentCamX - (f._x + f._parent._x))));
   }
   if(false)
   {
      var s = "";
      var n = 0;
      var layers = [_root.Course.BackGFX, _root.Course.FrontGFX];
      var i = 0;
      while(i < 2)
      {
         var L = layers[i];
         var k;
         for(k in L)
         {
            if(L[k].State == "Flying" && L[k].clip._totalframes == 4 && n < 3)
            {
               var b = L[k].body.getBounds(_root);
               s += " | " + k + " _x=" + Math.round(L[k]._x * 10) / 10 + " _y=" + Math.round(L[k]._y * 10) / 10 + " clip=" + L[k].clip._currentframe + " body=(" + Math.round((b.xMin + b.xMax) / 2) + "," + Math.round((b.yMin + b.yMax) / 2) + ") xspeed=" + L[k].xspeed + " yspeed=" + L[k].yspeed;
               n++;
            }
         }
         i++;
      }
      trace("TEST t=" + t + s);
   }
};
onEnterFrame = function()
{
   CharCode();
};
