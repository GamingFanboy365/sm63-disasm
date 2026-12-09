stop();
_root.Invincible = false;
_root.Metal = false;
_root.Invisible = false;
_root.PowerTimer = 0;
_root.CharLives = 4;
_root.bgsong.stop();
_root.PauseGame = false;
_root.playpause = false;
trace("TEST: jumping to 9-08 (Goomba pipes after the Big Bully)");
_root.testtick = 0;
_root.File = "A";
_root.LoadFile();
_root.CurrentPlayer = "Mario";
_root.PlayingLevelDesigner = false;
_root.Fluddpow = "";
_root.CharHP = 8;
gotoAndStop("Courseframe");
StartChar("9-08",0,0,0,0,100,"Mario","","Fromwhite");
// Probe steps: t=100 BackGFX and FrontGFX to frame 3 (what cutscene #6775 f295 does: Big Bully
// arena + the two pipes #6741); t=500 the Big Bully dies (HP 0, frame "dead", as lava does);
// log pipes, Goombas and frames. Mario's HP is refilled (the Goombas walk at him), and
// playpause is kept false from t=100.
_root.createEmptyMovieClip("probewatch",1048000);
_root.probewatch.onEnterFrame = function()
{
   _root.testtick++;
   var t = _root.testtick;
   var G = _root.Course.BackGFX;
   var F = _root.Course.FrontGFX;
   _root.CharHP = 8;
   if(t >= 100 && _root.playpause == true)
   {
      // the jump skips cutscene #6775, which is what normally ends the opening pause
      _root.playpause = false;
      _root.Course.Char.attack = false;
   }
   if(t == 100)
   {
      G.gotoAndStop(3);
      F.gotoAndStop(3);
      trace("TEST t=100 BackGFX and FrontGFX sent to frame 3");
   }
   if(t == 500)
   {
      G.bully1.HP = 0;
      G.bully1.frame = "dead";
      trace("TEST t=500 Big Bully killed (bully1 = " + G.bully1 + ")");
   }
   // pipes = FrontGFX children whose frame-1 script set the pause-aware onEnterFrame and that
   // have 40 frames (sprite #6741)
   var pipes = 0;
   var pf = "";
   var k;
   for(k in F)
   {
      if(F[k]._totalframes == 40 && typeof(F[k].onEnterFrame) == "function")
      {
         pipes++;
         pf += " " + F[k]._currentframe;
      }
   }
   var goombas = 0;
   for(k in G)
   {
      if(G[k].battleArena == true)
      {
         goombas++;
      }
   }
   if(t > 95 && (t % 50 == 0 || t == 101 || F._currentframe != _root.lastF))
   {
      trace("TEST t=" + t + " Back f" + G._currentframe + " Front f" + F._currentframe + " pipes=" + pipes + " (frames" + pf + ") playpause=" + _root.playpause + " PauseGame=" + _root.PauseGame + " goombas(live clips)=" + goombas + " onscreencount=" + G.onscreencount + " bully HP=" + G.bully1.HP + " deadcount=" + G.bully1.deadcount);
      _root.lastF = F._currentframe;
   }
};
onEnterFrame = function()
{
   CharCode();
};
