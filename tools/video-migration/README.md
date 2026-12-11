# Word Wall MP4 migration

The video map matches all 185 downloaded recordings, including older short links and the calculator recording referenced by a truncated URL. The MP4 backup archives contain the filenames expected by this map.

1. Identify the active Word Wall deployment and obtain its current application assets and Worker source. Run `python apply_video_map.py <assets>` to check the live build. A missing mapping stops the rewrite before any files change.
2. Upload the MP4s from the five backup archives to a private R2 bucket with object keys `word-wall/<filename>.mp4` and content type `video/mp4`. Bind the bucket to the existing Word Wall Worker.
3. Import `handleLessonVideo` from `lesson-videos.mjs` in the Worker. Call it before the general asset handler, passing the R2 binding and the existing authorization check for the member site or the one-hour preview. The authorization callback receives the request and a Boolean indicating the preview route. Return its response when non-null. Both the player and its MP4 request require the same authorization.
4. Run `python apply_video_map.py <assets> --write`. The rewritten URLs are relative to the Word Wall, so the existing dialog uses either the member route or the preview route.
5. Verify video start and seeking from an anchor chart, calculator tip, and lab in a staging deployment. Test signed-in access, valid preview access, and a direct signed-out MP4 request before publishing the new build.
