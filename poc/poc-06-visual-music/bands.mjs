export function bands(values, count=24) {
  if (!values.length || count<1) return [];
  count=Math.min(count,values.length);
  return Array.from({length:count},(_,i)=>{
    const start=Math.floor(i*values.length/count), end=Math.floor((i+1)*values.length/count);
    let sum=0; for(let j=start;j<end;j++) sum+=values[j];
    return Math.max(0,Math.min(1,sum/(end-start)/255));
  });
}
