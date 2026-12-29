// Calendar facts and relative generations are different kinds of evidence.
// Never derive a birth year from an event, death, relative or drawing position.
const now=new Date().getFullYear();
const approximate=/\b(?:ABT|ABOUT|CIRCA|CA|C|CAL|CALCULATED|EST|ESTIMATED|APPROX|APPROXIMATELY)\b|[~?≈]/i;
function yearOf(value){
  const text=String(value??'').trim();
  if(!text||/\b(?:AFT|AFTER|BEF|BEFORE|BET|BETWEEN|FROM|TO|UNTIL|BC|BCE)\b|[<>]/i.test(text))return null;
  // A short suffix can be a range (1810-12). Require a day for year-first numeric dates.
  const suffix=text.match(/\b\d{3,4}(\s*[-\/–—−]\s*\d{1,2}\b.*)/)?.[1];
  if(suffix&&!/^([-\/])(?:0?[1-9]|1[0-2])\1(?:0?[1-9]|[12]\d|3[01])\b/.test(suffix))return null;
  const years=text.match(/\b\d{3,4}\b/g);
  return years?.length===1&&+years[0]>0&&+years[0]<=now?+years[0]:null;
}

// Iterative Kosaraju traversal. A contradictory cycle has no defensible
// internal order, so treat its members as peers for layout only. This keeps
// every parent outside the cycle above their children, even on long chains.
function ancestorOrder(nodes){
  const finished=[],groups=[];
  for(const start of nodes.values()){
    if(start.visited)continue;
    const stack=[start];
    start.visited=true;
    while(stack.length){
      const n=stack.at(-1);
      if(n.next<n.children.length){
        const child=n.children[n.next++];
        if(child.visited)continue;
        child.visited=true;
        stack.push(child);
      }else finished.push(stack.pop());
    }
  }
  for(let i=finished.length-1;i>=0;i--){
    const start=finished[i];
    if(start.group)continue;
    const group=[start];
    start.group=group;
    groups.push(group);
    for(const n of group)for(const parent of n.parents)if(!parent.group){
      parent.group=group;
      group.push(parent);
    }
  }
  return groups;
}

export function chronology(model){
  const result=new Map(),nodes=new Map();
  for(const id of model.ids){
    const f=model.facts(id)||{},birth=f.born||f.proposedBorn;
    const year=yearOf(birth),died=yearOf(f.died);
    const proposed=!!((year&&(!f.born||approximate.test(birth)))||(died&&approximate.test(f.died)));
    result.set(id,{generation:null,year,died,proposed});
    nodes.set(id,{id,parents:[],children:[],partners:[],next:0});
  }
  for(const n of nodes.values()){
    for(const id of model.parents.get(n.id)||[]){
      const parent=nodes.get(id);
      if(!parent||parent===n)continue;
      n.parents.push(parent);
      parent.children.push(n);
    }
    for(const id of model.partners.get(n.id)||[]){
      const partner=nodes.get(id);
      if(partner&&partner!==n)n.partners.push(partner);
    }
  }
  const order=ancestorOrder(nodes);
  // A walk in both directions aligns siblings and spouses, including
  // collateral lines whose youngest known descendants span fewer levels.
  const families=[];
  for(const start of nodes.values()){
    if(start.level!==undefined)continue;
    const family=[start];
    start.level=0;
    for(const n of family){
      for(const [links,step] of [[n.parents,1],[n.children,-1],[n.partners,0]]){
        for(const next of links)if(next.level===undefined){
          next.level=n.level+step;
          family.push(next);
        }
      }
    }
    if(family.length>1)families.push(family);
  }
  // Resolve competing paths in a collapsed pedigree from youngest to oldest.
  for(let i=order.length-1;i>=0;i--){
    const group=order[i];
    let level=group[0].level;
    for(const n of group){
      level=Math.max(level,n.level);
      for(const child of n.children)if(child.group!==group)level=Math.max(level,child.level+1);
    }
    for(const n of group)n.level=level;
  }
  for(const family of families){
    let low=Infinity,high=-Infinity;
    for(const n of family){low=Math.min(low,n.level);high=Math.max(high,n.level)}
    if(low===high)continue;
    for(const n of family)result.get(n.id).generation=n.level-low;
  }
  return result;
}
