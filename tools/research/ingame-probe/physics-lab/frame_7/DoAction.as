stop();
// physics-lab: measure walking, running and jumping on a flat floor drawn far above 1-1.
// Set the character on the next line ("Mario" or "Luigi").
_root.labPlayer = "Mario";
_root.Invincible = false;
_root.Metal = false;
_root.Invisible = false;
_root.WingCap = false;
_root.PowerTimer = 0;
_root.CharLives = 4;
_root.bgsong.stop();
_root.PauseGame = false;
_root.playpause = false;
_root.testtick = 0;
_root.File = "A";
_root.LoadFile();
_root.CurrentPlayer = _root.labPlayer;
_root.PlayingLevelDesigner = false;
_root.Fluddpow = "";
_root.CharHP = 8;
trace("LAB start player=" + _root.labPlayer);
gotoAndStop("Courseframe");
StartChar("1-1",0,0,0,0,100,_root.labPlayer,"","Fromwhite");
_root.k = {L:false, R:false, U:false, D:false, Z:false};
_root.KeyLEFT = function() { return _root.k.L; };
_root.KeyRIGHT = function() { return _root.k.R; };
_root.KeyUP = function() { return _root.k.U; };
_root.KeyDOWN = function() { return _root.k.D; };
_root.KeyZ = function() { return _root.k.Z; };
_root.KeySPACE = function() { return false; };
_root.KeySPIN = function() { return false; };
_root.KeyX = function() { return false; };
_root.KeySHIFT = function() { return false; };
// The camera scrolls by moving every course layer and Char together (MoveAllPlats), so all
// positions here are relative to the Platforms layer: FY and X0 are Platforms-local.
_root.FY = -3000;
_root.X0 = -2000;
// Tests: name, length in ticks. Each starts with a reset (teleport, speeds 0, face right)
// and 30 settling ticks; keys() gives the keys for tick s of the test (s from 0).
_root.tests = ["walk", "run", "jumpheld", "jumptap", "combo", "combotap", "backflip", "divejump", "rollout"];
_root.testlen = {walk:150, run:160, jumpheld:70, jumptap:70, combo:200, combotap:200, backflip:90, divejump:110, rollout:140};
_root.ti = -1;
_root.s = 0;
_root.landed = -1;
_root.lastair = false;
_root.keysFor = function(name, s, C)
{
   var k = {L:false, R:false, U:false, D:false, Z:false};
   if(name == "walk")
   {
      k.R = true;
   }
   else if(name == "run")
   {
      k.R = s < 3 || s >= 6;
   }
   else if(name == "jumpheld")
   {
      k.U = s < 2 || C.air == true;
   }
   else if(name == "jumptap")
   {
      k.U = s < 1;
   }
   else if(name == "combo")
   {
      // walk 60 ticks to reach speed, then chain three jumps: Up held in the air,
      // released on the landing tick, pressed again on the next tick.
      k.R = true;
      if(s >= 60)
      {
         if(C.air == true)
         {
            k.U = true;
         }
         else
         {
            k.U = s == 60 || _root.landed >= 0 && s - _root.landed >= 1;
         }
      }
   }
   else if(name == "combotap")
   {
      // as combo, but Up is only pressed for 2 ticks per jump (released in the air)
      k.R = true;
      if(s >= 60)
      {
         k.U = s < 62 || _root.landed >= 0 && s - _root.landed >= 1 && s - _root.landed < 3;
      }
   }
   else if(name == "backflip")
   {
      // Down on the ground starts the Dive slide; then Up + the direction opposite to facing.
      // SM63 faces right when _xscale < 0 (the reset below sets -100), so Left is opposite.
      k.D = s < 6;
      k.U = s >= 6 && (s < 9 || C.air == true);
      k.L = s >= 6 && s < 12;
   }
   else if(name == "divejump")
   {
      // walk, jump, press Down at the apex (air dive)
      k.R = s < 60;
      k.U = s >= 60 && s < 62;
      k.D = s >= 62 && C.air == true && C.yspeed >= 0 && s < 100;
   }
   else if(name == "rollout")
   {
      // walk, dive on the ground at speed, then Up without holding Right (roll-out)
      k.R = s < 60;
      k.D = s >= 60 && s < 64;
      k.U = s >= 64 && (s < 67 || C.air == true);
   }
   return k;
};
_root.createEmptyMovieClip("probewatch",1048000);
_root.probewatch.onEnterFrame = function()
{
   _root.testtick++;
   var t = _root.testtick;
   var C = _root.Course.Char;
   _root.CharHP = 8;
   if(t == 60)
   {
      var P = _root.Course.Platforms;
      var f = P.createEmptyMovieClip("labfloor", P.getNextHighestDepth());
      f.beginFill(65280);
      f.moveTo(-6000, _root.FY);
      f.lineTo(6000, _root.FY);
      f.lineTo(6000, _root.FY + 400);
      f.lineTo(-6000, _root.FY + 400);
      f.lineTo(-6000, _root.FY);
      f.endFill();
      trace("LAB floor drawn at Platforms-local y=" + _root.FY + " Platforms at (" + P._x + "," + P._y + ") jumpspeed=" + _root.jumpspeed + " Luigijumpspeed=" + _root.Luigijumpspeed + " walkspeed=" + _root.walkspeed + " tall=" + C.tall + " wide=" + C.wide);
   }
   if(t < 70)
   {
      return;
   }
   if(_root.ti < 0 || _root.s >= 30 + _root.testlen[_root.tests[_root.ti]])
   {
      _root.ti++;
      if(_root.ti >= _root.tests.length)
      {
         if(_root.ti == _root.tests.length)
         {
            trace("LAB done");
         }
         _root.k = {L:false, R:false, U:false, D:false, Z:false};
         return;
      }
      _root.s = 0;
      _root.landed = -1;
      C._x = _root.X0 + _root.Course.Platforms._x;
      C._y = _root.FY - 1 + _root.Course.Platforms._y;
      C.xspeed = 0;
      C.yspeed = 0;
      C._xscale = -100;
      C.attack = false;
      C.attackFrame = "";
      C.doublejump = 0;
      trace("LAB test " + _root.tests[_root.ti]);
   }
   var name = _root.tests[_root.ti];
   var s = _root.s - 30;
   if(_root.lastair == true && C.air == false && s >= 0)
   {
      _root.landed = s;
   }
   _root.lastair = C.air;
   if(s < 0)
   {
      _root.k = {L:false, R:false, U:false, D:false, Z:false};
   }
   else
   {
      _root.k = _root.keysFor(name, s, C);
   }
   var ks = (_root.k.L ? "L" : "") + (_root.k.R ? "R" : "") + (_root.k.U ? "U" : "") + (_root.k.D ? "D" : "");
   if(s >= -1)
   {
      var PL = _root.Course.Platforms;
      trace("LAB " + name + " s=" + s + " keys=" + ks + " x=" + (C._x - PL._x) + " y=" + (C._y - PL._y) + " xs=" + C.xspeed + " ys=" + C.yspeed + " air=" + C.air + " st=" + C.attack + "/" + C.attackFrame + " dj=" + C.doublejump + " cf=" + C.charClip._currentframe + " rot=" + C._rotation);
   }
   _root.s++;
};
onEnterFrame = function()
{
   CharCode();
};
