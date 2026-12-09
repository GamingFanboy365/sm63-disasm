frame = 1;
onEnterFrame = function()
{
   if(_root.PauseGame == false)
   {
      oldframe = frame;
      frame += _root.Course.Char.xspeed;
      if(Math.abs(_root.Course.Char.xspeed) < 1)
      {
         count++;
      }
      else
      {
         count = 0;
      }
      if(frame > 10 && frame <= 20 && !(oldframe > 10 && oldframe <= 20) || frame > 50 && frame <= 60 && !(oldframe > 50 && oldframe <= 60))
      {
         _root.playWalkSound();
      }
      if(_root.Course.Char.Ice == true)
      {
         frame -= _root.Course.Char.xspeed / 2;
         if(Key.isDown(39))
         {
            frame += 3;
         }
         if(Key.isDown(37))
         {
            frame -= 3;
         }
      }
      if(count < 92)
      {
         gotoAndStop(Math.round(frame) * 1 / 1);
      }
      else if(_root.CharHP <= 3)
      {
         gotoAndStop("Idle2");
      }
      else
      {
         gotoAndStop("Idle");
      }
      if(frame >= 80)
      {
         frame = 1;
      }
      if(frame <= 0)
      {
         frame = 80;
      }
   }
   else
   {
      stop();
   }
};
