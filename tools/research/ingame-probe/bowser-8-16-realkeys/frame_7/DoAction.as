stop();
_root.cheatHit = true;
_root.cheatIdle = true;
_root.Invincible = false;
_root.Metal = false;
_root.Invisible = false;
_root.PowerTimer = 0;
_root.CharLives = 4;
_root.bgsong.stop();
_root.PauseGame = false;
_root.playpause = false;
trace("TEST: jumping to 8-16 (reactive bot, real keyboard; cheatHit=" + _root.cheatHit + " cheatIdle=" + _root.cheatIdle + ")");
_root.testtick = 0;
_root.File = "A";
_root.LoadFile();
_root.CurrentPlayer = "Mario";
_root.PlayingLevelDesigner = false;
_root.Fluddpow = "";
_root.CharHP = 8;
gotoAndStop("Courseframe");
StartChar("8-16",0,-250,0,-350,100,"Mario","","Fromwhite");
// Reactive bot driving REAL key presses: it traces "KEYS <letters>" and run_ruffle.js with
// RUFFLE_KEYS=1 presses/releases them in Chromium, so the game's own Key.isDown wrappers run.
// Cheats, switchable with cheatHit / cheatIdle above (the rest always on): Mario's HP is refilled every tick, MarioHit is a no-op, Mario is placed
// 200 px behind Bowser's tail at the start of each attempt, and Bowser's idle timer is held
// at 0 while he is idle so he never starts a fire/jump attack. Grab, spin, throw, bomb hits,
// hurt/recover and the defeat hand-off are all the game's own code.
// Cheat: Mario cannot be hurt or knocked back (a thrown Bowser's body still hurts Mario,
// because of the always-true hitbox guard; the knockback sends him off the arena).
if(_root.cheatHit)
{
   _root.MarioHit = function(a, b, c, d, e, f)
   {
      _root.marioHits++;
   };
}
_root.bot = {phase:"wait", t0:0, dir:"", spinfor:0, attempts:0, hits:0};
_root.keys = {};
_root.botstep = function()
{
   var b = _root.bot;
   var B = _root.Course.FrontGFX.Bowser;
   var C = _root.Course.Char;
   var t = _root.testtick;
   _root.keys = {};
   if(_root.cheatHit)
   {
      _root.CharHP = 8;
   }
   if(_root.cheatIdle && B.attack != true)
   {
      B.idlecount = 0;
      B.idlecounts = 0;
   }
   if(t < 100)
   {
      return undefined;
   }
   if(b.phase == "wait")
   {
      if(B.attack != true && B.air == false && C.attack != true && C.air == false && B.HP > 0)
      {
         var s = B._xscale / 100;
         if(b.lo == undefined)
         {
            // floor = solid Platforms pixels 4 px below Bowser's feet, scanned out from him
            var gx = Math.round(B._x);
            var floorat = function(x)
            {
               var pt = {x:x, y:B._y + 4};
               _root.Course.FrontGFX.localToGlobal(pt);
               return _root.Course.Platforms.hitTest(pt.x,pt.y,true);
            };
            var x = gx;
            while(x > gx - 1500 && floorat(x - 5))
            {
               x -= 5;
            }
            b.lo = x + 40;
            x = gx;
            while(x < gx + 1500 && floorat(x + 5))
            {
               x += 5;
            }
            b.hi = x - 40;
            trace("TEST arena floor x " + (b.lo - 40) + ".." + (b.hi + 40) + " (Bowser at " + gx + ")");
         }
         var tx = Math.max(b.lo, Math.min(b.hi, B._x + s * 200));
         if(Math.abs(tx - B._x) < 110)
         {
            B._xscale = - B._xscale;
            s = - s;
            tx = Math.max(b.lo, Math.min(b.hi, B._x + s * 200));
            trace("TEST t=" + t + " (bot turned Bowser round: too close to the edge)");
         }
         C._x = _root.Course.FrontGFX._x + tx;
         C._y = _root.Course.FrontGFX._y + B._y;
         C.xspeed = 0;
         C.yspeed = 0;
         b.dir = s > 0 ? "L" : "R";
         b.phase = "run";
         b.t0 = t;
         b.attempts++;
         trace("TEST t=" + t + " attempt " + b.attempts + " from " + (s > 0 ? "right" : "left") + " of Bowser HP=" + B.HP);
      }
   }
   else if(b.phase == "run")
   {
      _root.keys[b.dir] = true;
      if(b.attempts <= 2 && (t - b.t0) % 3 == 0)
      {
         trace("TEST t=" + t + "   run: Mario " + C.attackFrame + " air=" + C.air + " x=" + Math.round(C._x - _root.Course.FrontGFX._x) + " y=" + Math.round(C._y - _root.Course.FrontGFX._y) + " xs=" + C._xscale + " xspeed=" + Math.round(C.xspeed * 10) / 10 + " | Bowser x=" + Math.round(B._x) + " y=" + Math.round(B._y) + " xs=" + B._xscale + " blink=" + B.blink + " tailhit=" + B.tail.hitTest(C.charClip.body));
      }
      if(Math.abs(C._x - _root.Course.FrontGFX._x - B._x) < 80)
      {
         _root.keys.D = true;
      }
      if(B.attackFrame == "spin" && B.attack == true)
      {
         b.phase = "spin";
         b.t0 = t;
         b.spinfor = 20 + random(60);
         trace("TEST t=" + t + " grabbed; throwing after " + b.spinfor);
      }
      else if(t - b.t0 > 45)
      {
         b.phase = "wait";
         trace("TEST t=" + t + " grab failed (Mario " + C.attackFrame + ", Bowser " + B.attackFrame + ")");
      }
   }
   else if(b.phase == "spin")
   {
      if(Math.floor((t - b.t0) / 4) % 2 == 0)
      {
         _root.keys.L = true;
      }
      else
      {
         _root.keys.R = true;
      }
      if(t - b.t0 >= b.spinfor)
      {
         _root.keys = {S:true};
      }
      if(B.attackFrame == "tossed")
      {
         b.phase = "flight";
         b.t0 = t;
      }
      else if(t - b.t0 > 200)
      {
         b.phase = "wait";
         trace("TEST t=" + t + " spin did not end in a throw (Bowser " + B.attack + "/" + B.attackFrame + ")");
      }
   }
   else if(b.phase == "flight")
   {
      if(B.attack != true && B.air == false)
      {
         b.phase = "wait";
      }
   }
   return undefined;
};
// Watcher clip: RemoveCourse() sets _root.onEnterFrame = null, so log the root frame from here.
_root.createEmptyMovieClip("probewatch",1048000);
_root.probewatch.n = 0;
// The bot runs here too, so it survives a lost life (the game replaces _root.onEnterFrame).
_root.probewatch.onEnterFrame = function()
{
   this.n++;
   _root.testtick++;
   if(_root.Course.FrontGFX.Bowser != undefined)
   {
      _root.botstep();
      var ks = (_root.keys.L ? "L" : "") + (_root.keys.R ? "R" : "") + (_root.keys.D ? "D" : "") + (_root.keys.S ? "S" : "");
      if(ks != _root.lastks)
      {
         trace("KEYS " + ks);
         _root.lastks = ks;
      }
      var real = (Key.isDown(37) ? "L" : "") + (Key.isDown(39) ? "R" : "") + (Key.isDown(40) ? "D" : "") + (Key.isDown(32) ? "S" : "");
      if(real != _root.lastreal && this.n < 400)
      {
         trace("TEST t=" + _root.testtick + " Key.isDown now [" + real + "] (bot wants [" + ks + "])");
         _root.lastreal = real;
      }
   }

   if(_root._currentframe != this.lastroot || this.n % 64 == 0)
   {
      trace("TEST watch n=" + this.n + " root=" + _root._currentframe + " Bowser HP=" + _root.Course.FrontGFX.Bowser.HP + " CinemaMessage=" + _root.CinemaMessage.substr(0,40));
      this.lastroot = _root._currentframe;
   }
   var B = _root.Course.FrontGFX.Bowser;
   var G = _root.Course.BackGFX;
   var bombs = "" + G.bombgfx1._currentframe + G.bombgfx2._currentframe + G.bombgfx3._currentframe + G.bombgfx4._currentframe + G.bombgfx5._currentframe;
   var sig = B.attack + "/" + B.attackFrame + " HP=" + B.HP + " gb=" + B.gettingbackoncourse + " bombs=" + bombs + " root=" + _root._currentframe + " Mario=" + _root.Course.Char.attackFrame + " MarioHP=" + _root.CharHP + " lives=" + _root.CharLives;
   if(sig != _root.lastsig || _root.testtick % 320 == 0)
   {
      trace("TEST t=" + _root.testtick + " Bowser " + sig + " at (" + Math.round(B._x) + "," + Math.round(B._y) + ")");
      _root.lastsig = sig;
   }
};
onEnterFrame = function()
{
   CharCode();
};
