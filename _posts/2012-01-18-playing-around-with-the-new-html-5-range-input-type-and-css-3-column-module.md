---
layout: post
title: "Playing around with the new HTML 5 range input type and CSS 3 column module"
date: 2012-01-18T07:41:22.705697-05:00
tags: ["HTML5", "CSS3", "range"]
author: "adminKris"
guid: "1c3adb39-ef82-4c62-83a6-f193179858c5"
redirect_from:
  - /PermaLink,guid,1c3adb39-ef82-4c62-83a6-f193179858c5.aspx/
  - /CommentView,guid,1c3adb39-ef82-4c62-83a6-f193179858c5.aspx/
  - /PlayingAroundWithTheNewHTML5RangeInputTypeAndCSS3ColumnModule.aspx/
  - /2012/01/18/PlayingAroundWithTheNewHTML5RangeInputTypeAndCSS3ColumnModule.aspx/
published: true
comments: true
show_on_front: true
last_modified_at: 2012-01-18T07:45:07.555203-05:00
image:
  path: /images/posts/2012-01-18-playing-around-with-the-new-html-5-range-input-type-and-css-3-column-module.png
  alt: "Playing around with the new HTML 5 range input type and CSS 3 column module"
---

In a [former post](/2012/01/17/css-3-new-column-module.html "CSS 3 column module") I already presented the new [CSS 3 column module](/2012/01/17/css-3-new-column-module.html "CSS 3 column module") and some funky stuff one can do with it.

However sometimes you want to provide your end users the possibility to decide for themselves how many columns they want to see. The following sample will do just that with the help of some javascript and the new HTML 5 [range input type](http://dev.w3.org/html5/spec/Overview.html#range-state-type-range "HTML 5 range input type").

The following CSS is used to style up some range of text from the beginning:

```css
#test {
    column-count: 3;
    column-rule:2px solid #000;
    column-gap:80px;
}
```

to style up a div element with id test:

```xml
<h3>How many columns?</h3>
<input type="range" min="1" max="5" onchange="changeColumnCount(this)">
<div id="test">
    <p>Lorem ipsum dolor sit amet, consectetur adipiscing elit. Nulla dignissim mattis justo,
      sit amet volutpat turpis convallis vel. Etiam pulvinar tincidunt diam, sit amet ornare justo
    </p>
</div>
```

Note the type of the input element: **range**. I specified the min and max values so there can be only one column or a maximum of five columns. The onchange event will call the following javascript function which takes care of the behavior part and makes the magic happen:

```javascript
<script type="text/javascript">

    function changeColumnCount(meter) {

        document.getElementById('test').style.columnCount = meter.value;
    }

</script>
```

The meter value gets set to the column-count CSS property. Notice the way it is done in javascript, not via column-count but via the element’s property **style.columnCount**. Make sure that you have the casing right as javascript is a case sensitive language!

I used [Internet Explorer](http://windows.microsoft.com/en-us/internet-explorer/products/ie/home "Internet Explorer") 10 on Windows 8 and Opera on Windows 7 to test the feature:

[![IE10PreviewWin8](/images/IE10PreviewWin8_thumb.png "IE10PreviewWin8")](/images/IE10PreviewWin8_2.png)

[![IE10Win8](/images/IE10Win8_thumb.png "IE10Win8")](/images/IE10Win8_2.png)

The second IE10 is the Metro version. Note the number 4 coming over the meter. This shows up when dragging the slider from one value to another and disappears again when you release the slider.

The full code to test this out:

Have fun with this!

Grz, Kris.
