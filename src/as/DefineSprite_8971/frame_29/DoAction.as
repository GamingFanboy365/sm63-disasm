widt = 240;
heigh = 180;
rot = 0;
xs = 100;
rot = Number(_root.LDItemArray[itemnum][3]);
scaX = Number(_root.LDItemArray[itemnum][4]);
scaY = Number(_root.LDItemArray[itemnum][5]);
OnWait = _root.LDItemArray[itemnum][6];
OffWait = _root.LDItemArray[itemnum][7];
disabled = Boolean(Number(_root.LDItemArray[itemnum][8]));
offstart = _root.LDItemArray[itemnum][9];
startOff = Boolean(Number(_root.LDItemArray[itemnum][10]));
OEF = function()
{
   if(rot >= 360)
   {
      rot -= 360;
   }
   if(rot < 0)
   {
      rot += 360;
   }
   xnum = Math.round(_root.LDItemArray[itemnum][1]);
   ynum = Math.round(_root.LDItemArray[itemnum][2]);
   _root.LDItemArray[itemnum][3] = rot;
   _root.LDItemArray[itemnum][4] = Number(scaX);
   _root.LDItemArray[itemnum][5] = Number(scaY);
   _root.Scene2["Item" + itemnum]._rotation = _root.LDItemArray[itemnum][3];
   _root.Scene2["Item" + itemnum]._xscale = _root.LDItemArray[itemnum][4];
   _root.Scene2["Item" + itemnum]._yscale = _root.LDItemArray[itemnum][5];
};
ApplyF = function()
{
   _root.LDItemArray[itemnum][6] = Number(OnWait);
   _root.LDItemArray[itemnum][7] = Number(OffWait);
   _root.LDItemArray[itemnum][8] = Number(disabled);
   _root.LDItemArray[itemnum][9] = Number(offstart);
   _root.LDItemArray[itemnum][10] = Number(startOff);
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
