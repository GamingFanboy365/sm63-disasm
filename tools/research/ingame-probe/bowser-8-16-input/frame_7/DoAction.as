stop();
_root.Invincible = false;
_root.Metal = false;
_root.Invisible = false;
_root.PowerTimer = 0;
_root.CharLives = 4;
_root.bgsong.stop();
_root.PauseGame = false;
_root.playpause = false;
trace("TEST: jumping to 8-16 (scripted input)");
_root.testtick = 0;
_root.File = "A";
_root.LoadFile();
_root.CurrentPlayer = "Mario";
_root.PlayingLevelDesigner = false;
_root.Fluddpow = "";
_root.CharHP = 8;
gotoAndStop("Courseframe");
StartChar("8-16",0,-250,0,-350,100,"Mario","","Fromwhite");
// Scripted input: [first tick, last tick, key]; keys: L R U D Z S(pace)
_root.inputs = [[70,110,"R"],[80,95,"U"],[117,130,"L"],[125,130,"D"],[175,178,"S"]];
_root.held = function(k)
{
   var i = 0;
   while(i < _root.inputs.length)
   {
      var e = _root.inputs[i];
      if(_root.testtick >= e[0] && _root.testtick <= e[1] && e[2] == k)
      {
         return true;
      }
      i++;
   }
   return false;
};
_root.KeyLEFT = function() { return _root.held("L"); };
_root.KeyRIGHT = function() { return _root.held("R"); };
_root.KeyUP = function() { return _root.held("U"); };
_root.KeyDOWN = function() { return _root.held("D"); };
_root.KeyZ = function() { return _root.held("Z"); };
_root.KeySPACE = function() { return _root.held("S"); };
onEnterFrame = function()
{
   CharCode();
   _root.testtick++;
   var B = _root.Course.FrontGFX.Bowser;
   var C = _root.Course.Char;
   var cx = C._x - _root.Course.FrontGFX._x;
   var cy = C._y - _root.Course.FrontGFX._y;
   if(_root.testtick >= 110 && _root.testtick <= 330 && (_root.testtick % 8 == 0 || (_root.testtick >= 115 && _root.testtick <= 140) || C.attackFrame != _root.lastcaf || B.attackFrame != _root.lastbaf || B.HP != _root.lasthp))
   {
      trace("TEST t=" + _root.testtick + " Mario " + C.attack + "/" + C.attackFrame + " air=" + C.air + " at (" + Math.round(cx) + "," + Math.round(cy) + ") xs=" + C._xscale + " HP=" + _root.CharHP + " | Bowser " + B.attack + "/" + B.attackFrame + " HP=" + B.HP + " gb=" + B.gettingbackoncourse + " at (" + Math.round(B._x) + "," + Math.round(B._y) + ") xs=" + B._xscale);
      _root.lastcaf = C.attackFrame;
      _root.lastbaf = B.attackFrame;
      _root.lasthp = B.HP;
   }
};
