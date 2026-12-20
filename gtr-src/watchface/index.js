function digits(style) {
  const paths = [];
  for (let n = 0; n < 10; n++) paths.push('images/' + style + '/' + n + '.png');
  return paths;
}

function clock(style, x, y, level) {
  const numbers = digits(style);
  const colon = 'images/' + style + '/colon.png';
  hmUI.createWidget(hmUI.widget.IMG_TIME, {
    hour_zero: 1, hour_startX: x, hour_startY: y, hour_align: hmUI.align.LEFT,
    hour_array: numbers, hour_space: 0,
    hour_unit_en: colon, hour_unit_sc: colon, hour_unit_tc: colon,
    minute_zero: 1, minute_follow: 1, minute_align: hmUI.align.LEFT,
    minute_startY: y, minute_array: numbers, minute_space: 0,
    show_level: level
  });
}

WatchFace({
  build() {
    const active = hmUI.show_level.ONLY_NORMAL;
    const ambient = hmUI.show_level.ONLY_AOD === undefined ? hmUI.show_level.ONAL_AOD : hmUI.show_level.ONLY_AOD;
    hmUI.createWidget(hmUI.widget.IMG, {x: 0, y: 0, src: 'images/art.png', show_level: active});
    clock('time', 98, 198, active);
    const numbers = digits('calendar');
    hmUI.createWidget(hmUI.widget.IMG_DATE, {
      month_startX: 193, month_startY: 292, month_zero: 1, month_align: hmUI.align.LEFT,
      month_en_array: numbers, month_sc_array: numbers, month_tc_array: numbers,
      month_unit_en: 'images/calendar/dash.png', month_unit_sc: 'images/calendar/dash.png',
      month_unit_tc: 'images/calendar/dash.png', month_space: 0,
      day_startY: 292, day_zero: 1, day_follow: 1, day_align: hmUI.align.LEFT,
      day_en_array: numbers, day_sc_array: numbers, day_tc_array: numbers,
      day_space: 0, show_level: active
    });
    hmUI.createWidget(hmUI.widget.IMG, {x: 0, y: 0, src: 'images/ambient.png', show_level: ambient});
    clock('ambient_time', 148, 212, ambient);
  }
});
