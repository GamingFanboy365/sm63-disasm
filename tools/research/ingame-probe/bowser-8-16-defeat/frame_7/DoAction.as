stop();
_root.Invincible = false;
_root.Metal = false;
_root.Invisible = false;
_root.PowerTimer = 0;
_root.CharLives = 4;
_root.bgsong.stop();
_root.PauseGame = false;
_root.playpause = false;
trace("TEST: jumping to 8-16 (bomb hit test)");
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
   var G = _root.Course.BackGFX;
   if(_root.testtick == 100)
   {
      var bb = G.bomb1.getBounds(_root);
      var bo = B.body.getBounds(_root);
      trace("TEST bomb1 local=(" + Math.round(G.bomb1._x) + "," + Math.round(G.bomb1._y) + ") w=" + G.bomb1._width + " h=" + G.bomb1._height + " visible=" + G.bomb1._visible + " alpha=" + G.bomb1._alpha + " stageBounds=" + Math.round(bb.xMin) + "," + Math.round(bb.yMin) + "," + Math.round(bb.xMax) + "," + Math.round(bb.yMax));
      trace("TEST bowser.body w=" + B.body._width + " h=" + B.body._height + " stageBounds=" + Math.round(bo.xMin) + "," + Math.round(bo.yMin) + "," + Math.round(bo.xMax) + "," + Math.round(bo.yMax) + " FrontGFX=(" + G._parent.FrontGFX._x + "," + G._parent.FrontGFX._y + ") BackGFX=(" + G._x + "," + G._y + ")");
      trace("TEST bombgfx1 frame=" + G.bombgfx1._currentframe);
      B.attack = true;
      B.attackFrame = "tossed";
      B.xspeed = 10;
      B.yspeed = -3;
      B._x = G.bomb1._x + G._x - G._parent.FrontGFX._x - 80;
      B._y = G.bomb1._y + G._y - G._parent.FrontGFX._y;
      B.gettingbackoncourse = false;
      B.HP = 1;
      trace("TEST placed Bowser on bomb1 at (" + B._x + "," + B._y + ")");
   }
   if(_root.testtick >= 100 && (_root.testtick <= 106 || _root.testtick % 16 == 0) && _root.testtick <= 700)
   {
      trace("TEST end t=" + _root.testtick + " rootFrame=" + _root._currentframe + " BackGFX.endcount=" + G.endcount + " FrontGFX.defeated=" + G._parent.FrontGFX.defeated + " bowserFrame=" + B._currentframe);
      trace("TEST t=" + _root.testtick + " HP=" + B.HP + " attack=" + B.attack + "/" + B.attackFrame + " air=" + B.air + " gb=" + B.gettingbackoncourse + " bodyHitsBomb1=" + B.body.hitTest(G.bomb1) + " bombgfx1=" + G.bombgfx1._currentframe + " pos=(" + Math.round(B._x) + "," + Math.round(B._y) + ")");
   }
};
