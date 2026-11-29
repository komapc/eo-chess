// Первый адрес сайта, tp-chess.lipu.dev, навсегда переадресуется на tp.chess.lipu.dev
// (в пару к eo.chess.lipu.dev) с тем же путём и параметрами. Остальное — статика из public/.
const OLD = 'tp-chess.lipu.dev';
const NEW = 'tp.chess.lipu.dev';

export default {
  fetch(request, env) {
    const url = new URL(request.url);
    if (url.hostname === OLD) {
      url.hostname = NEW;
      return Response.redirect(url.toString(), 301);
    }
    return env.ASSETS.fetch(request);
  },
};
