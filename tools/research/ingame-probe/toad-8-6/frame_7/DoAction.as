stop();
_root.Invincible = false;
_root.Metal = false;
_root.Invisible = false;
_root.PowerTimer = 0;
_root.CharLives = 4;
_root.bgsong.stop();
_root.PauseGame = false;
_root.playpause = false;
trace("TEST: jumping to 8-6 (captive Toad)");
_root.testtick = 0;
_root.File = "A";
_root.LoadFile();
_root.CurrentPlayer = "Mario";
_root.PlayingLevelDesigner = false;
_root.Fluddpow = "";
_root.CharHP = 8;
gotoAndStop("Courseframe");
StartChar("8-6",0,0,0,0,100,"Mario","","Fromwhite");
// Input: Z is tapped (3 ticks down) every 30 ticks from tick 120 while the Toad exists;
// once the Toad is gone, Right is held for 90 ticks to see whether Mario can move.
_root.gone = 0;
_root.KeyZ = function() { return _root.testtick >= 120 && _root.gone == 0 && _root.testtick % 30 < 3; };
_root.KeyRIGHT = function() { return _root.gone > 30 && _root.gone < 120; };
_root.KeyLEFT = function() { return false; };
_root.KeyUP = function() { return false; };
_root.KeyDOWN = function() { return false; };
_root.KeySPACE = function() { return false; };
_root.createEmptyMovieClip("probewatch",1048000);
_root.probewatch.onEnterFrame = function()
{
   _root.testtick++;
   var t = _root.testtick;
   var G = _root.Course.BackGFX;
   var C = _root.Course.Char;
   if(_root.toad == undefined && G != undefined)
   {
      for(var k in G)
      {
         if(G[k].M1Txt == "<b>YES!!!</b>")
         {
            _root.toad = G[k];
            trace("TEST t=" + t + " found captive Toad " + k + " at (" + G[k]._x + "," + G[k]._y + ")");
         }
      }
   }
   var T = _root.toad;
   if(t == 99 && T != undefined)
   {
      // collision map around the Toad: # = Platforms solid, T = Toad talk box, 10 px cells
      var y = 800;
      while(y <= 980)
      {
         var row = "";
         var x = 700;
         while(x <= 1100)
         {
            var pt = {x:x, y:y};
            G.localToGlobal(pt);
            var tb = T.box.getBounds(G);
            if(x >= tb.xMin && x <= tb.xMax && y >= tb.yMin && y <= tb.yMax)
            {
               row += "T";
            }
            else
            {
               row += _root.Course.Platforms.hitTest(pt.x,pt.y,true) ? "#" : ".";
            }
            x += 10;
         }
         trace("TEST map y=" + y + " " + row);
         y += 10;
      }
   }
   if(t == 100 && T != undefined)
   {
      // the cage is Platforms.invisground: Mario needs the Vanish Cap (Invisible) to enter it
      _root.Invisible = true;
      _root.PowerTimer = 3000;
      C._x = G._x + T._x - 10;
      C._y = G._y + T._y - 5;
      C.xspeed = 0;
      C.yspeed = 0;
      var bb = T.box.getBounds(G);
      trace("TEST t=100 Mario placed next to the Toad; Toad talk box x " + Math.round(bb.xMin) + ".." + Math.round(bb.xMax) + " y " + Math.round(bb.yMin) + ".." + Math.round(bb.yMax));
   }
   if(t == 590)
   {
      // report every write to playpause / Char.attack around the Toad's exit
      _root.watch("playpause",function(prop, oldv, newv)
      {
         trace("TEST t=" + _root.testtick + " write _root.playpause = " + newv);
         return newv;
      });
      T.watch("action",function(prop, oldv, newv)
      {
         trace("TEST t=" + _root.testtick + " write Toad.action = " + newv);
         return newv;
      });
      C.watch("attackFrame",function(prop, oldv, newv)
      {
         trace("TEST t=" + _root.testtick + " write Char.attackFrame = " + newv);
         return newv;
      });
      C.watch("attack",function(prop, oldv, newv)
      {
         trace("TEST t=" + _root.testtick + " write Char.attack = " + newv);
         return newv;
      });
   }
   if(t > 100 && _root.gone == 0 && (T._name == undefined || T._parent == undefined))
   {
      _root.gone = 1;
      trace("TEST t=" + t + " Toad clip is gone");
   }
   else if(_root.gone > 0)
   {
      _root.gone++;
   }
   var sig = "Phase=" + T.Phase + " action=" + T.action + " msg=[" + _root.ToadMessage.substr(0,24) + "] playpause=" + _root.playpause + " Mario " + C.attack + "/" + C.attackFrame + " air=" + C.air + " x=" + Math.round(C._x - G._x) + " Camcenter=" + _root.Camcenter._name + " zoom=" + _root.CameraZoom + " near=" + T.HitTestF() + " bz=" + Math.round(T.bz._alpha) + " y=" + Math.round(C._y - G._y) + " invis=" + _root.Invisible;
   if(t > 95 && (sig != _root.lastsig || t % 60 == 0) && t < 1600)
   {
      trace("TEST t=" + t + " " + sig);
      _root.lastsig = sig;
   }
};
onEnterFrame = function()
{
   CharCode();
};
