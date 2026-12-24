/* Shared script. Data is stored in the browser (localStorage) and mirrors the database tables:
   Users, Vehicles, ParkingSlots, Bookings. */
var KEY = "smart_parking_demo";

function seed() {
  return {
    nextBooking: 1, nextSlot: 4,
    users: [{user_id:1,name:"Asha"},{user_id:2,name:"Ravi"}],
    vehicles: [{vehicle_id:1,user_id:1,vehicle_number:"KA03AB1234",vehicle_type:"Car"},
               {vehicle_id:2,user_id:2,vehicle_number:"KA01XY9999",vehicle_type:"Car"}],
    slots: [{slot_id:1,slot_number:"P01",slot_type:"Car",status:"Available",hourly_rate:40},
            {slot_id:2,slot_number:"P02",slot_type:"Car",status:"Available",hourly_rate:40},
            {slot_id:3,slot_number:"P03",slot_type:"Bike",status:"Available",hourly_rate:25}],
    bookings: []
  };
}
function load() {
  try { var d = JSON.parse(localStorage.getItem(KEY)); if (d) return d; } catch (e) {}
  return seed();
}
function save(d) { try { localStorage.setItem(KEY, JSON.stringify(d)); } catch (e) {} }
function resetData() { try { localStorage.removeItem(KEY); } catch (e) {} location.reload(); }

/* who is logged in (demo): user 1, 2 or admin */
function currentUser() { try { return sessionStorage.getItem("who") || "1"; } catch (e) { return "1"; } }
function setUser(v) { try { sessionStorage.setItem("who", v); } catch (e) {} location.reload(); }

function esc(s) { var d = document.createElement("div"); d.textContent = s; return d.innerHTML; }
function fmt(dt) { return String(dt).replace("T", " "); }
function flash(msg, type) {
  var box = document.getElementById("flash");
  box.innerHTML = '<div class="flash ' + type + '">' + esc(msg) + '</div>';
}

function nav(active) {
  var who = currentUser(), admin = who === "admin";
  var links = [["book.html","Book a slot"],["my-bookings.html","My bookings"]];
  if (admin) links = links.concat([["admin-slots.html","Admin: slots"],["admin-bookings.html","Admin: bookings"],["admin-report.html","Admin: report"]]);
  var h = links.map(function (l) { return '<a href="' + l[0] + '"' + (l[0] === active ? ' class="on"' : '') + '>' + l[1] + '</a>'; }).join("");
  h += '<span class="sp"></span><span class="who">Demo login:</span><select id="who" style="width:auto;padding:4px">' +
       '<option value="1">Asha (user 1)</option><option value="2">Ravi (user 2)</option><option value="admin">Admin</option></select>' +
       '<button class="light" onclick="if(confirm(\'Reset all sample data?\'))resetData()">Reset data</button>';
  document.getElementById("nav").innerHTML = h;
  var sel = document.getElementById("who"); sel.value = who;
  sel.onchange = function () { setUser(sel.value); };
  if (!admin && active.indexOf("admin") === 0) {
    document.querySelector("main").innerHTML = "<h1>Access denied</h1><p>Only the admin can open this page. Use the demo login at the top right.</p>";
    return false;
  }
  return true;
}

/* ---- booking rules (same as the database design) ---- */
function bookSlot(vehicleId, slotId, start, end) {
  var d = load(), uid = +currentUser();
  var a = new Date(start), b = new Date(end);
  if (!vehicleId || !slotId || isNaN(a) || isNaN(b)) return ["error","Please fill in all fields correctly."];
  if (b <= a) return ["error","End time must be after start time."];
  if (a < new Date()) return ["error","Start time cannot be in the past."];
  var v = d.vehicles.filter(function (x) { return x.vehicle_id === +vehicleId && x.user_id === uid; })[0];
  if (!v) return ["error","That vehicle is not registered to you."];
  var s = d.slots.filter(function (x) { return x.slot_id === +slotId; })[0];
  if (!s) return ["error","Slot not found."];
  if (s.status !== "Available") return ["error","That slot is not available."];
  var clash = d.bookings.some(function (x) {
    return x.slot_id === s.slot_id && x.booking_status === "Booked" && new Date(x.start_time) < b && new Date(x.end_time) > a;
  });
  if (clash) return ["error","That slot is already booked for this time."];
  var hours = Math.ceil((b - a) / 3600000), total = hours * s.hourly_rate;
  d.bookings.push({booking_id:d.nextBooking++, user_id:uid, vehicle_id:v.vehicle_id, slot_id:s.slot_id,
                   start_time:start, end_time:end, total_amount:total, booking_status:"Booked"});
  s.status = "Occupied";
  save(d);
  return ["success","Booking confirmed. " + hours + " hour(s), total Rs. " + total.toFixed(2) + "."];
}
function cancelBooking(id) {
  var d = load(), admin = currentUser() === "admin", uid = +currentUser();
  var b = d.bookings.filter(function (x) { return x.booking_id === id; })[0];
  if (!b || (!admin && b.user_id !== uid)) return ["error","Booking not found."];
  if (b.booking_status !== "Booked") return ["error","This booking is already cancelled."];
  b.booking_status = "Cancelled";
  var still = d.bookings.some(function (x) { return x.slot_id === b.slot_id && x.booking_status === "Booked"; });
  if (!still) d.slots.forEach(function (s) { if (s.slot_id === b.slot_id) s.status = "Available"; });
  save(d);
  return ["success","Booking cancelled."];
}
