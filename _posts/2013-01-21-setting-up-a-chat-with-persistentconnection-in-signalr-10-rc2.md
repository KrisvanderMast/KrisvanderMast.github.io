---
layout: post
title: "Setting up a chat with PersistentConnection in SignalR 1.0 rc2"
date: 2013-01-21T16:20:37.610242-05:00
tags: ["SignalR"]
author: "adminKris"
guid: "5cf58903-3ca2-4bb3-832e-c294d8883410"
redirect_from:
  - /PermaLink,guid,5cf58903-3ca2-4bb3-832e-c294d8883410.aspx/
  - /CommentView,guid,5cf58903-3ca2-4bb3-832e-c294d8883410.aspx/
  - /SettingUpAChatWithPersistentConnectionInSignalR10Rc2.aspx/
  - /2013/01/21/SettingUpAChatWithPersistentConnectionInSignalR10Rc2.aspx/
published: true
comments: true
show_on_front: true
last_modified_at: 2013-01-22T01:28:11.498628-05:00
image:
  path: /images/posts/2013-01-21-setting-up-a-chat-with-persistentconnection-in-signalr-10-rc2.png
  alt: "Setting up a chat with PersistentConnection in SignalR 1.0 rc2"
---

Today I was going through a [video from BUILD 2012 where Damian Edwards and David Fowler are talking about SignalR](http://channel9.msdn.com/Events/Build/2012/3-034 "Building Real-time Web Apps with ASP.NET SignalR"). Normally people tend to make use of the Hub abstraction as it’s pretty easy to set up. In the video the technique of making use of a PersistentConnection class approach is shown and as I wanted to try that one out I found out that the the rc2 version got some [breaking changes](https://web.archive.org/web/20130703153943/https://github.com/SignalR/SignalR/blob/master/ReleaseNotes.md "SignalR changes") *(archived)* and I had to find a way around it.

If you want to follow along then here are the steps I took:

Create a new web application. I used an empty MVC 4 one. Open the package manager console and get the prerelease version of [SignalR](http://signalr.net/ "SignalR").

PM> **Install-Package Microsoft.AspNet.SignalR –Pre**

After you let it install everything create a new class and let it inherit from **PersistentConnection**. Override the OnReceived method. That’s right, the async suffix was dropped.

```csharp
using System.Threading.Tasks;
using Microsoft.AspNet.SignalR;

namespace SignalR1rc2PersistentConnectionTest
{
   public class ChatConnection : PersistentConnection
   {
       protected override Task OnReceived(IRequest request, string connectionId, string data)
       {
           return Connection.Broadcast(data);
       }
   }
}
```

In the global.asax simply write the following line in the global.asax’ Application\_Start method. Be sure that the setting up of the route needs to be done before setting up other routes:

```csharp
   public class MvcApplication : HttpApplication
   {
       protected void Application_Start()
       {
           RouteTable.Routes.MapConnection<ChatConnection>("chat", "/chat");

           AreaRegistration.RegisterAllAreas();

           WebApiConfig.Register(GlobalConfiguration.Configuration);
           FilterConfig.RegisterGlobalFilters(GlobalFilters.Filters);
           RouteConfig.RegisterRoutes(RouteTable.Routes);
       }
   }
```

If you’re used to passing in something like “chat/{\*operation}” as second parameter for MapConnection as I tried first as well then you’ll see in this rc2 a fat 404 returning. Simply passing in “/chat” works. Funny enough while I was fiddling around with the code it turned out that passing in null, “” or simply “chat” also worked out for me. I like to keep things in sync with client code so I opted in this sample for “/chat” to keep things simple.

Now create a new html file:

```xml
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml">
<head>
   <title></title>
</head>
<body>
   <input type="text" value="" id="msg" />
   <input type="button" value="Send" id="send" />

   <ul id="messages">
   </ul>

   <script src="Scripts/jquery-1.9.0.js"></script>
   <script src="Scripts/jquery.signalR-1.0.0-rc2.js"></script>
   <script>

       $(function () {

           var conn = $.connection('/chat');

           conn.received(function (data) {
               $('#messages').append('<li>' + data + '</li>');
           });

           conn.start().done(function () {
               $('#send').on('click', function () {
                   var msg = $('#msg').val();
                   conn.send(msg);
               });
           });

       });

   </script>
</body>
</html>
```

Besides adding references to both jQuery and the SignalR scripts the interesting part is in the custom script where the connection is set up, received data from the server gets captured and appended to the ul element. After starting the promise in the form of the done function makes sure that there’s no race condition with the click event of the send button.

A screen capture of the websockets going back and forth in the browser says more than enough. I used IIS Express 8 and Chrome 24 and the built in dev tools for this:

[![SignalR captured websockets with Chrome dev tools](/images/SignalR_websockets_captured_thumb.png "SignalR captured websockets with Chrome dev tools")](/images/SignalR_websockets_captured_2.png)

As I spent some time figuring out the differences between former versions and the new rc2 I hope this may be of convenience for future readers.

Grz, Kris.
