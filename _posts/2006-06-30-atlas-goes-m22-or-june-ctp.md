---
layout: post
title: "Atlas goes M2.2 or June CTP"
date: 2006-06-30T11:57:28.787000-07:00
tags: ["ASP.NET", "Atlas"]
author: "adminKris"
guid: "1d4dae9c-99d3-450a-874c-a805b10b4769"
redirect_from:
  - /PermaLink,guid,1d4dae9c-99d3-450a-874c-a805b10b4769.aspx/
  - /CommentView,guid,1d4dae9c-99d3-450a-874c-a805b10b4769.aspx/
  - /AtlasGoesM22OrJuneCTP.aspx/
  - /2006/06/30/AtlasGoesM22OrJuneCTP.aspx/
published: true
comments: true
show_on_front: true
last_modified_at: 2006-06-30T12:37:44.833932-07:00
image:
  path: /images/aspnet-card.png
  alt: "ASP.NET logo"
---

Dynamic updatepanels, bugfixes, ...

I just read it on [Nikhil's blog](https://web.archive.org/web/20121005112830/http://www.nikhilk.net/Entry.aspx?id=134) *(archived)* and downloaded it from the the [Atlas site](https://web.archive.org/web/20120726163532/http://atlas.asp.net/default.aspx?tabid=47&subtabid=471) *(archived)*.

Details of the new CTP:

UpdatePanel:

* UpdatePanels can be added to a page dynamically throughout the page lifecycle, including UpdatePanels inside templates. UpdatePanels now also work inside WebParts, and WebParts can be inside UpdatePanels.* UpdatePanel will preserve cookies set during an async postback when Response.Redirect() is called. This fixes Login control scenarios where an authorization cookie is set and the user gets redirected to the previous page.

Networking:

* ServiceMethod uses default error handler if none specified.* XsltBridgeTransformer now works with VirtualPathProviders* DBNull.Value now should be serialized as null* ServiceReferences now support optional InlineProxy attribute for generating service proxies in the page rather than through a serviceurl/js script reference.* Fix for scenarios where web service proxy contained the wrong port (webfarms, port forwarding)

Drag and Drop:

* Drag and drop will no longer produce debug output* Interactive HTML elements (input, button, textarea, select, label, anchors with an href) can no longer be dragged directly

Miscellaneous Changes:

* Date.toFormattedString improvements* Client-side data: SaveData fix for strongly-typed DataSets

I for one hope that the RTM version is coming close.

Grz, Kris.
