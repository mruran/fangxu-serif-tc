export const configuration = {
  "fonts": {
    "fangxu": {
      "label": "方序宋體",
      "url": new URL("./Fangxu-VF-0.1.2.ttf.gz",import.meta.url).href,
      "bytes": 93206104,
      "sha": "7d1777a10c67bc44e9b141afb80f241d516e07577ed19c9a3fdf630cdb270394"
    }
  },
  "axes": {
    "wght": "axis"
  },
  "license": {
    "sha": "9ff5bb567e1b92c801fc1069e5fbf992ff8efccacb9db94e5959a5b3ba9bb903"
  }
};
configuration.license.url = new URL('../preview/OFL.txt',import.meta.url).href;
