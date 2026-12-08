// Pure blocked-motion fixture for a dry, fixed-axis edge smear. World units.
// Front camera is fixed for all three tests; only the pad rack mode changes.
export const envelope = Object.freeze({halfLength:.36, halfWidth:.29, top:.018});
const pad = {x:.05, halfWidth:.045, workingZ:.295, parkedZ:.535, workingY:.016, parkedY:.11};
const poses = Object.freeze({beforeLift: "parked", afterLift: "working", afterFix: "parked"});
const clamp = (n,min,max)=>Math.max(min,Math.min(max,n));
export function slideFrame(mode, progress) {
  if (!Object.hasOwn(poses,mode)) throw new RangeError("Unknown rack pose");
  if (!Number.isFinite(progress)||progress<0||progress>1) throw new RangeError("Expected a frame fraction in [0, 1]");
  const working = poses[mode]==="working";
  const z = working ? pad.workingZ : pad.parkedZ;
  const y = working ? pad.workingY : pad.parkedY;
  const x = -1.03+2.06*progress;
  const overlaps = z-pad.halfWidth < envelope.halfWidth && z+pad.halfWidth > -envelope.halfWidth;
  const canMark = overlaps && y <= envelope.top;
  const currentLocalX = pad.x-x;
  const left = clamp(currentLocalX,-envelope.halfLength,envelope.halfLength);
  const mark = canMark && left < envelope.halfLength ? {
    startX:left, endX:envelope.halfLength,
    minZ:Math.max(z-pad.halfWidth,-envelope.halfWidth),
    maxZ:Math.min(z+pad.halfWidth,envelope.halfWidth),
  } : null;
  return {x,padX:pad.x,padY:y,padZ:z,contact:canMark && Math.abs(currentLocalX)<=envelope.halfLength,mark};
}
