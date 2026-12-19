// Original, deterministic cut-paper landscape. Coordinates are in the banner's viewBox.
function landscape(utility) {
  let seed = 7576
  const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647
  const n = (x) => Math.round(x * 10) / 10
  function tree(id) {
    const side = (direction) => {
      let s = ''
      for (let i = 0; i < 16; i++) {
        const y = 6 + i * 5 + random() * 2
        const w = (1.8 + i * 0.87) * direction * (0.74 + random() * 0.45)
        s += `L${n(w * 0.5)} ${n(y)}l${n(w * 0.55)} 4 0 1 ${n(-w * 0.48)} -1 ${n(w * 0.12)} 2 ${n(-w * 0.6)} -3`
      }
      return '<path d="M0 0 ' + s + 'L0 78Z"/>'
    }
    return `<g id="p${id}"><path d="M0 0L2 99H-2Z"/>${side(1)}${side(-1)}</g>`
  }
  const pine = (x, y, h) =>
    `<use href="#p${Math.floor(random() * 4)}" transform="translate(${n(x)} ${n(y - h)}) scale(${n(h * 13) / 1000} ${n(h * 10) / 1000})"/>`
  function ridge(points, color, height = 0, jitter = 3) {
    let path = '',
      forest = ''
    for (let i = 1; i < points.length; i++) {
      const [a, b] = points[i - 1],
        [c, d] = points[i]
      for (let x = a; x < c; x += 3) {
        const y =
          b +
          ((d - b) * (x - a)) / (c - a) +
          jitter *
            (random() -
              0.5 +
              0.56 * Math.sin(x * 0.12) +
              0.47 * Math.sin(x * 0.036))
        path += `L${x} ${n(y)}`
        if (height && random() < 0.85)
          forest += pine(x, y + 3, height * (random() ** 2 + 0.34) + 4)
      }
    }
    return `<g fill="${color}"><path d="M0 330${path} V330Z"/>${forest}</g>`
  }
  const tower = utility
    ? `<path fill="#294f46" d="M-32 -80H32L20 -56H-20Z M-32 -82V-99L0 -109L32 -99V-82Z"/><path stroke="#294f46" stroke-width="4" d="M-17 -57L-23 0 M17 -57L23 0 M-18 -56L22 0 M18 -56L-22 0"/>`
    : `<g stroke="#203f37" fill="none" stroke-linejoin="round">
    <path stroke-width="5" d="M-32 6L-23 -75H23L32 6M-15 4L-9 -75M12 3L10 -75"/>
    <path stroke-width="2.2" d="M-29 -5L11 -40L-23 -73M12 -4L-26 -40L10 -73M29 -7L11 -40L24 -73M-27 -40H27"/>
    <path stroke-width="3" d="M-31 -4L17 -40L-23 -73M-36 -73H34"/>
    <path stroke-width="1.4" d="M-31 -13L17 -49L-23 -82M-13 -18v-9M3 -30v-9M0 -53v-10"/>
    <path fill="#2c4f43" d="M-25 -75V-108H24V-75Z"/>
    <path fill="#fac16b" d="M-23 -105H8V-89H-23Z"/>
    <path fill="#b38958" d="M11 -105H22V-89H11Z"/>
    <path stroke-width="2" d="M-15 -106V-88M-7 -106V-88M1 -106V-88M16 -106V-88M-1 -119V-133"/>
    <path fill="#193d35" d="M-34 -107L-9 -121L11 -120L33 -107Z"/>
    <path fill="#90482b" stroke="none" d="M-34 -108L-9 -121L6 -121L14 -108Z"/>
    <path stroke-width="1.6" d="M-36 -73V-85H34V-73M-29 -85V-73M27 -85V-73M-35 -80H33"/>
    <path fill="#173c34" d="M-38 -75H36V-70H-38Z"/>
  </g>`
  return `<svg aria-hidden="true" width="100%" height="100%" viewBox="0 0 1440 320" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    ${[0, 1, 2, 3].map(tree).join('')}
    <linearGradient id="sky" x2="0.25" y2="1"><stop stop-color="#f4f1de"/><stop offset=".56" stop-color="#fae3ae"/><stop offset="1" stop-color="#f8c38a"/></linearGradient>
    <linearGradient id="mist"><stop offset=".21" stop-color="#f8f6ed"/><stop offset=".32" stop-color="#f8f6ed" stop-opacity=".98"/><stop offset=".44" stop-color="#f8f6ed" stop-opacity=".72"/><stop offset=".63" stop-color="#f8f6ed" stop-opacity="0"/></linearGradient>
    <linearGradient id="lake" x2="0" y2="1"><stop stop-color="#fbe4b5"/><stop offset="1" stop-color="#88ada0"/></linearGradient>
    <filter id="paper"><feTurbulence type="fractalNoise" baseFrequency=".55" numOctaves="3" stitchTiles="stitch"/></filter>
  </defs>
  <rect width="1440" height="320" fill="url(#sky)"/>
  <circle cx="978" cy="102" r="65" fill="#f5a354"/>
  <g fill="#fff7df" opacity=".7"><path d="M536 70Q616 61 674 62Q739 45 791 64L895 69Z M882 91L951 86L986 91Z M1094 51L1166 43L1221 44L1280 52Z M1175 72L1333 64L1393 72Z"/></g>
  ${ridge(
    [
      [0, 160],
      [510, 106],
      [633, 111],
      [709, 89],
      [737, 101],
      [788, 72],
      [866, 107],
      [926, 131],
      [974, 114],
      [1043, 83],
      [1071, 91],
      [1125, 78],
      [1196, 103],
      [1309, 75],
      [1443, 103],
    ],
    '#e3c18d',
    0,
    4,
  )}
  ${ridge(
    [
      [0, 168],
      [601, 111],
      [710, 138],
      [799, 105],
      [846, 132],
      [909, 150],
      [970, 136],
      [986, 139],
      [1067, 118],
      [1114, 104],
      [1165, 123],
      [1282, 84],
      [1443, 120],
    ],
    '#b4b895',
    0,
    4,
  )}
  ${ridge(
    [
      [0, 150],
      [526, 159],
      [610, 132],
      [655, 138],
      [710, 109],
      [765, 136],
      [850, 156],
      [959, 186],
      [1011, 169],
      [1057, 165],
      [1134, 136],
      [1171, 138],
      [1321, 107],
      [1443, 92],
    ],
    '#88a28a',
    0,
    4,
  )}
  ${ridge(
    [
      [0, 193],
      [613, 170],
      [708, 143],
      [746, 152],
      [837, 184],
      [915, 204],
      [993, 185],
      [1055, 186],
      [1090, 177],
      [1182, 142],
      [1443, 105],
    ],
    '#638d77',
    9,
  )}
  <path fill="url(#lake)" d="M570 207H1310V320H570Z"/>
  <g fill="#fbe4b5">${Array.from({ length: 46 }, () => `<path opacity=".54" d="M${n(870 + random() * 126)} ${n(210 + random() * 101)}h${n(random() * 68)}v1h-65Z"/>`).join('')}</g>
  ${ridge(
    [
      [0, 177],
      [485, 141],
      [592, 166],
      [710, 184],
      [755, 196],
      [841, 211],
      [868, 224],
      [901, 229],
      [905, 234],
      [952, 247],
      [974, 252],
      [977, 327],
    ],
    '#497663',
    15,
  )}
  <path fill="url(#lake)" d="M883 231Q1003 245 1024 269L1000 325H917Q997 264 858 248L757 231Z"/>
  ${ridge(
    [
      [0, 330],
      [905, 329],
      [1036, 271],
      [1056, 256],
      [1152, 208],
      [1269, 161],
      [1443, 98],
    ],
    '#396652',
    23,
  )}
  <path fill="#3a6857" d="M999 207Q1060 202 1084 188L1142 199L1043 237L952 222L913 218Z"/>
  <path fill="#244f42" d="M1180 211L1127 215L1089 227L993 237L1050 242L957 253L1007 256L966 260L942 269L1011 263L1093 249Z"/>
  ${ridge(
    [
      [0, 305],
      [491, 249],
      [590, 220],
      [709, 235],
      [794, 260],
      [877, 277],
      [952, 320],
      [962, 330],
    ],
    '#305e4c',
    32,
  )}
  <g transform="translate(1180 194)">${tower}</g>
  ${ridge(
    [
      [0, 340],
      [841, 345],
      [997, 288],
      [1050, 260],
      [1087, 235],
      [1124, 223],
      [1140, 202],
      [1171, 192],
      [1213, 193],
      [1250, 200],
      [1302, 169],
      [1443, 146],
    ],
    '#214e40',
    0,
    6,
  )}
  <path fill="#42614b" d="M1134 212L1171 189L1212 192L1187 198L1162 225L1173 202L1137 232L1092 241Z M1064 258L1116 239L1095 256L1101 247Z"/>
  <g fill="#214e40">${[
    [1092, 237, 53],
    [1120, 221, 77],
    [1136, 209, 37],
    [1231, 201, 55],
    [1254, 204, 92],
    [1279, 196, 50],
    [1304, 189, 130],
    [1345, 186, 85],
    [1371, 155, 118],
    [1403, 153, 156],
  ]
    .map((a) => pine(...a))
    .join('')}</g>
  ${ridge(
    [
      [0, 320],
      [549, 315],
      [659, 265],
      [771, 309],
      [889, 344],
      [1070, 301],
      [1145, 290],
      [1276, 229],
      [1443, 190],
    ],
    '#143e34',
    54,
  )}
  <g fill="#12382f">${[
    [1275, 306, 132],
    [1319, 308, 191],
    [1353, 306, 149],
    [1393, 310, 276],
    [1432, 300, 206],
    [687, 315, 120],
    [722, 316, 72],
    [751, 329, 85],
    [632, 298, 95],
  ]
    .map((a) => pine(...a))
    .join('')}</g>
  <g fill="#324d40">${[
    [814, 54, 0.98],
    [852, 71, 0.66],
    [776, 61, 0.52],
    [889, 38, 0.6],
  ]
    .map(
      ([x, y, z]) =>
        `<path transform="translate(${x} ${y}) scale(${z})" d="M-19 -4Q-6 -5 0 1Q8 -8 20 -7Q8 -5 0 5Q-8 -2 -19 -4"/>`,
    )
    .join('')}</g>
  <rect width="1440" height="320" fill="url(#mist)"/>
  <rect width="1440" height="320" filter="url(#paper)" opacity=".15" class="paper"/>
  </svg>`
}
