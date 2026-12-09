stop();
_root.Invincible = false;
_root.Metal = false;
_root.Invisible = false;
_root.PowerTimer = 0;
_root.CharLives = 4;
_root.bgsong.stop();
_root.PauseGame = false;
_root.playpause = false;
trace("TEST: jumping to 9-03-2");
_root.testtick = 0;
_root.File = "A";
_root.LoadFile();
_root.CurrentPlayer = "Mario";
_root.PlayingLevelDesigner = false;
gotoAndStop("Courseframe");
StartChar("9-03-2",-270,-990,-270,-990,100,"Mario","","StarIn",true);
onEnterFrame = function()
{
   CharCode();
   _root.testtick++;
   if(_root.testtick % 32 == 0 && _root.testtick <= 320)
   {
      var c = _root.Course.BackGFX.cannon2;
      trace("TEST t=" + _root.testtick + " PauseGame=" + _root.PauseGame + " cannon2 frame=" + c._currentframe + " cannonsetup=" + c.cannonsetup + " Cannonvar=" + _root.Course.BackGFX.Cannonvar + " attack=" + _root.Course.Char.attack);
   }
   if(_root.testtick == 160)
   {
      trace("TEST: simulating switch (Cannonvar = true)");
      _root.Course.BackGFX.Cannonvar = true;
   }
   var cc = _root.Course.BackGFX.cannon2;
   if(_root.testtick == 2)
   {
      cc.play = function()
      {
         trace("TEST HOOK play() on cannon2 t=" + _root.testtick + " PauseGame=" + _root.PauseGame + " frame=" + this._currentframe);
         MovieClip.prototype.play.call(this);
      };
      cc.gotoAndPlay = function(f)
      {
         trace("TEST HOOK gotoAndPlay(" + f + ") on cannon2 t=" + _root.testtick);
         MovieClip.prototype.gotoAndPlay.call(this,f);
      };
      cc.nextFrame = function()
      {
         trace("TEST HOOK nextFrame() on cannon2 t=" + _root.testtick);
         MovieClip.prototype.nextFrame.call(this);
      };
      cc.gotoAndStop = function(f)
      {
         trace("TEST HOOK gotoAndStop(" + f + ") on cannon2 t=" + _root.testtick);
         MovieClip.prototype.gotoAndStop.call(this,f);
      };
   }
   if(cc._currentframe != _root.lastcf || _root.Course.BackGFX._currentframe != _root.lastbf)
   {
      trace("TEST change t=" + _root.testtick + " cannon2 frame=" + cc._currentframe + " BackGFX frame=" + _root.Course.BackGFX._currentframe + " charX=" + _root.Course.Char._x + " charY=" + _root.Course.Char._y);
      _root.lastcf = cc._currentframe;
      _root.lastbf = _root.Course.BackGFX._currentframe;
   }
   if(_root.testtick >= 160)
   {
      _root.Course.Char.attack = false;
   }
};
