// k6 run -e BASE_URL=https://xxxx.cloudfront.net load-test/carga.js
import http from "k6/http";
import { check } from "k6";

export const options = { stages: [{ duration: "30s", target: 15 }, { duration: "3m", target: 30 }, { duration: "30s", target: 0 }] };

export default function () {
  const res = http.get(`${__ENV.BASE_URL}/api/ordenes`);
  check(res, { "200": (r) => r.status === 200 });
}
