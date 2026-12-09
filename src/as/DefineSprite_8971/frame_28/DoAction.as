widt = 230;
heigh = 220;
rot = 0;
xs = 100;
count = _root.LDItemArray[itemnum][3];
waittime = _root.LDItemArray[itemnum][4];
groundwaittime = _root.LDItemArray[itemnum][5];
fallspeed = _root.LDItemArray[itemnum][6];
fallaccel = _root.LDItemArray[itemnum][7];
riseaccel = _root.LDItemArray[itemnum][8];
risespeed = _root.LDItemArray[itemnum][9];
Xrange = _root.LDItemArray[itemnum][10];
chase = _root.LDItemArray[itemnum][11];
trace("count is " + count);
trace("waittime is " + waittime);
trace("groundwaittime is " + groundwaittime);
OEF = function()
{
   xnum = Math.round(_root.LDItemArray[itemnum][1]);
   ynum = Math.round(_root.LDItemArray[itemnum][2]);
};
ApplyF = function()
{
   _root.LDItemArray[itemnum][3] = Number(count);
   _root.LDItemArray[itemnum][4] = Number(waittime);
   _root.LDItemArray[itemnum][5] = Number(groundwaittime);
   _root.LDItemArray[itemnum][6] = Number(fallspeed);
   _root.LDItemArray[itemnum][7] = Number(fallaccel);
   _root.LDItemArray[itemnum][8] = Number(riseaccel);
   _root.LDItemArray[itemnum][9] = Number(risespeed);
   _root.LDItemArray[itemnum][10] = Number(Xrange);
   _root.LDItemArray[itemnum][11] = Number(chase);
   frame = undefined;
   _Y = 1000;
   trace("Applied");
   gotoAndStop("blank");
};
CancelF = function()
{
   frame = undefined;
   _Y = 1000;
   trace("Canceled");
   gotoAndStop("blank");
};
DeleteF = function()
{
   _root.DeleteItem(itemnum);
   frame = undefined;
   _Y = 1000;
   trace("Deleted");
   gotoAndStop("blank");
};
