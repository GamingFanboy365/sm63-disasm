stop();
_root.bgsong.stop();
_root.PauseGame = false;
_root.playpause = false;
trace("TEST: removeMovieClip on timeline instances; _X = undefined / NaN");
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
   var t = _root.testtick;
   var G = _root.Course.BackGFX;
   var k;
   if(t == 100)
   {
      // pick timeline-placed objects (negative depth) of BackGFX
      var picked = [];
      for(k in G)
      {
         if(typeof(G[k]) == "movieclip" && G[k].getDepth() < 0 && picked.length < 3)
         {
            picked.push(G[k]);
         }
      }
      _root.a = picked[0];
      _root.b = picked[1];
      _root.c = picked[2];
      trace("TEST picked " + _root.a + " (depth " + _root.a.getDepth() + "), " + _root.b + " (depth " + _root.b.getDepth() + "), " + _root.c + " (depth " + _root.c.getDepth() + ")");
      // a: removeMovieClip as the object's own code would (this.removeMovieClip() run inside it)
      _root.a.probeRemove = function() { this.removeMovieClip(); };
      _root.a.probeRemove();
      // b: swapDepths to a positive depth first, then remove
      _root.b.swapDepths(G.getNextHighestDepth());
      _root.b.removeMovieClip();
      // c: _X = undefined / NaN from inside the clip
      var x0 = _root.c._x;
      // tellTarget makes the clip the target, as for code inside it
      _root.vu = undefined;
      _root.vn = Number("abc");
      _root.v5 = x0 + 5;
      tellTarget(_root.c)
      {
         _X = _root.vu;
      }
      var x1 = _root.c._x;
      tellTarget(_root.c)
      {
         _X = _root.vn;
      }
      var x2 = _root.c._x;
      tellTarget(_root.c)
      {
         _X = _root.v5;
      }
      var x3 = _root.c._x;
      trace("TEST c._x: start " + x0 + ", after _X = undefined " + x1 + ", after _X = NaN " + x2 + ", after _X = start+5 " + x3);
   }
   if(t == 103)
   {
      trace("TEST after 3 frames: a still there = " + (_root.a._name != undefined) + " (" + _root.a + "), b still there = " + (_root.b._name != undefined) + " (" + _root.b + ")");
   }
};
onEnterFrame = function()
{
   CharCode();
};
