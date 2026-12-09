url2 = _root._url;
url = url2.split(".");
passed = "Originally obtained from Newgrounds.com";
i = 0;
while(i < url.length)
{
   trace(url[i].toLowerCase());
   if(url[i].toLowerCase() == "ungrounded")
   {
      passed = "Newgrounds.com Version.";
   }
   i++;
}
if(url2.charAt(8).toLowerCase() == "c")
{
   passed = "Running off of computer. Originally obtained from Newgrounds.com";
}
trace(passed);
