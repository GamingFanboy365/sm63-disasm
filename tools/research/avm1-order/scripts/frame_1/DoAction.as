stop();
trace("CMP false==\"\" -> " + (false == ""));
trace("CMP 0==\"\" -> " + (0 == ""));
trace("CMP Number(\"\") -> " + Number(""));
trace("CMP !\"Hover\"==\"\" -> " + (!"Hover" == ""));
trace("CMP !\"\"==\"\" -> " + (!"" == ""));
_root.tick = 0;
function mk(parent, name, depth, label)
{
   var c = parent.createEmptyMovieClip(name,depth);
   c.onEnterFrame = function()
   {
      if(_root.tick <= 7)
      {
         trace("t" + _root.tick + " @" + getTimer() + "ms " + label);
      }
   };
   return c;
}
mk(_root,"Course",10,"Course");
mk(Course,"Char",1,"Course.Char");
mk(Course.Char,"charClip",1,"Course.Char.charClip");
mk(Course.Char.charClip,"frame",1,"Course.Char.charClip.frame");
mk(Course,"Platforms",0,"Course.Platforms(created-last,depth0)");
spr.onEnterFrame = function()
{
   if(_root.tick <= 7)
   {
      trace("t" + _root.tick + " @" + getTimer() + "ms spr(timeline-placed)");
   }
};
_root.onEnterFrame = function()
{
   _root.tick++;
   if(_root.tick > 7)
   {
      if(_root.tick == 8)
      {
         trace("DONE");
      }
      return undefined;
   }
   trace("t" + _root.tick + " @" + getTimer() + "ms ROOT begin");
   if(_root.tick == 3)
   {
      Course.Char.charClip.frame.removeMovieClip();
      mk(Course.Char.charClip,"frame",1,"Course.Char.charClip.frame(recreated-t3)");
      trace("t3 ROOT recreated charClip.frame");
   }
   if(_root.tick == 5)
   {
      trace("t5 ROOT before spr.gotoAndStop(2)");
      spr.gotoAndStop(2);
      trace("t5 ROOT after spr.gotoAndStop(2)");
   }
   trace("t" + _root.tick + " ROOT end");
};
trace("SETUP done");
