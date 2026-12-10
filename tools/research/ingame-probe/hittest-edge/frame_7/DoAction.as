stop();
// hittest-edge: find where Platforms.hitTest(x, y, true) switches from false to true,
// scanning down columns near Mario's start in 1-1, in steps of 1/20 px (one twip).
_root.AutoQuality = false;
_root.BGquality = "HIGH";
_root.bgsong.stop();
_root.PauseGame = false;
_root.File = "A";
_root.LoadFile();
_root.CurrentPlayer = "Mario";
_root.PlayingLevelDesigner = false;
_root.CharHP = 8;
gotoAndStop("Courseframe");
StartChar("1-1",0,0,0,0,100,"Mario","","Fromwhite");
_root.KeyLEFT = function() { return false; };
_root.KeyRIGHT = function() { return false; };
_root.KeyUP = function() { return false; };
_root.KeyDOWN = function() { return false; };
_root.edgeTick = 0;
_root.createEmptyMovieClip("edgewatch",1048002);
_root.edgewatch.onEnterFrame = function()
{
   _root.edgeTick++;
   if(_root.edgeTick != 40)
   {
      return;
   }
   _root.PauseGame = true;
   var PL = _root.Course.Platforms;
   var C = _root.Course.Char;
   var cx = C._x - PL._x;
   var cy = C._y - PL._y;
   trace("EDGE char local x=" + cx + " y=" + cy + " Platforms at " + PL._x + "," + PL._y + " scale " + PL._xscale + " stage " + _root._xscale);
   // 1) columns every 0.5 px for 40 px; rows every twip over 30 px (Platforms-local)
   var i = 0;
   while(i <= 80)
   {
      var lx = cx - 20 + i * 0.5;
      var j = 0;
      var hit = -1;
      while(j <= 600)
      {
         var ly = cy - 15 + j * 0.05;
         var p = {x:lx, y:ly};
         PL.localToGlobal(p);
         if(PL.hitTest(p.x, p.y, true))
         {
            hit = ly;
            break;
         }
         j++;
      }
      trace("EDGE x=" + lx + " top=" + hit);
      i++;
   }
   _root.y0 = PL._y;
   _root.qx = cx;
   _root.qy = cy;
   _root.edgePhase = 0;
   _root.edgeK = 0;
   _root.edgewatch.onEnterFrame = _root.edgeStep;
   return;
   trace("EDGE done");
};
// 2) move the layer by k * 0.3 px, then scan the same column twice: at once (same
//    script) and on the next frame. Positions are in stage coordinates.
_root.scanCol = function(PL)
{
   var q = {x:_root.qx, y:_root.qy};
   PL.localToGlobal(q);
   var j = 0;
   while(j <= 800)
   {
      var gy = q.y - 20 + j * 0.05;
      if(PL.hitTest(q.x, gy, true))
      {
         return gy;
      }
      j++;
   }
   return -1;
};
_root.edgeStep = function()
{
   var PL = _root.Course.Platforms;
   if(_root.edgeK >= 12)
   {
      if(_root.edgeK == 12)
      {
         trace("EDGE done");
      }
      _root.edgeK = 13;
      return;
   }
   if(_root.edgePhase == 0)
   {
      PL._y = _root.y0 + _root.edgeK * 0.3;
      var now = _root.scanCol(PL);
      trace("EDGE move dy=" + (PL._y - _root.y0) + " same-frame edge=" + now + " geometric(ruffle)-expected moves with dy");
      _root.edgePhase = 1;
   }
   else
   {
      trace("EDGE      dy=" + (PL._y - _root.y0) + " next-frame edge=" + _root.scanCol(PL));
      _root.edgePhase = 0;
      _root.edgeK++;
   }
};
onEnterFrame = function()
{
   if(_root.PauseGame == false)
   {
      CharCode();
   }
};
