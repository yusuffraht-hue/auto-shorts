import {envelope,slideFrame} from './envelope-path.mjs';
const modes={letters_clean:'beforeLift',letters_mark:'afterLift',letters_fixed:'afterFix',letters_hook:'afterLift',letters_lower:'beforeLift',letters_clear:'afterLift'};
export function letterStage({T,box,mesh,circle}) {
  return {
    matches:effect=>Object.hasOwn(modes,effect),
    create({moving,focusX,shot,actors}) {
      actors.forEach(a=>a.root.visible=false);
      const stage=new T.Group();stage.position.set(focusX,.97,0);moving.add(stage);
      box(stage,0x7e4e3f,[0,-.145,0],[3.4,.25,2.0],true);
      box(stage,0xc49266,[0,-.070,0],[3.44,.128,2.05],true);
      box(stage,0xa16b4d,[0,-.05,-.535],[2.88,.17,.08],true);
      box(stage,0x65736e,[0,-.003,.33],[2.88,.016,.021],true,.1);
      box(stage,0x567970,[.05,.50,-.44],[.49,1,.135],true);
      box(stage,0x698879,[.05,.98,-.09],[.49,.13,.77],true);
      box(stage,0x47655e,[.05,.25,-.18],[.43,.055,.71],true);
      const stamp=new T.Group();stage.add(stamp);
      const rack=box(stage,0xab7959,[.05,.30,.10],[.084,.084,.52],true);
      box(stage,0x58485a,[0,-.321,0],[5,.065,4.8],true);
      for(let i=-2;i<=2;i++){
        box(stage,0x455760,[i*.48,.025,-.80],[.39,.086,.22],true);
        box(stage,0xd1b887,[i*.48,.075,-.80],[.24,.016,.13],true);
      }
      box(stamp,0x312137,[0,.010,0],[.148,.020,.090],true);
      box(stamp,0xba805b,[0,.057,0],[.18,.086,.112],true);
      box(stamp,0xc99d61,[0,.126,-.02],[.066,.084,.065],true);
      mesh(circle,stamp,0xb28754,[0,.175,-.02],[.131,.028,.132]);
      const letter=new T.Group();stage.add(letter);
      box(letter,0xffefc6,[0,.008,0],[2*envelope.halfLength,.017,2*envelope.halfWidth],true,.18);
      for(const sign of [-1,1]) {
        box(letter,0xbb986f,[.043,.0181,sign*.105],[.42,.001,.008],true).rotation.y=sign*.47;
      }
      box(letter,0xa94c41,[-.14,.020,.08],[.079,.005,.055],true);
      const usedMail=new T.Group();stage.add(usedMail);
      for(let i=0;i<3;i++){
        const page=new T.Group();usedMail.add(page);
        page.position.set(-.53+i*.06,.013+i*.018,.25+i*.23);
        page.rotation.y=.13*(i-1);
        box(page,0xffefc6,[0,0,0],[.71,.013,.32],true,.19);
        box(page,0x33243e,[0,.007,.138],[.63,.002,.037],true);
        box(page,0xaa5041,[.25,.008,-.102],[.067,.003,.052],true);
      }
      const hand=new T.Group();stage.add(hand);
      box(hand,0x3d7775,[0,.034,.286],[.202,.164,.43],true);
      box(hand,0xb48e70,[0,.037,.04],[.175,.112,.212],true,.07);
      const mark=box(letter,0x33243e,[0,.019,0],[1,.002,1],true);
      return {
        frame(u){
          const reveal=shot.effect==='letters_hook';
          const lowering=shot.effect==='letters_lower', clearing=shot.effect==='letters_clear';
          const t=T.MathUtils.smoothstep(u,.12,.78);
          const f=slideFrame(modes[shot.effect],T.MathUtils.smoothstep(u,.04,.84));
          if (lowering||clearing) {
            const a=slideFrame(lowering?'beforeLift':'afterLift',.5);
            const b=slideFrame(lowering?'afterLift':'afterFix',.5);
            f.padY=T.MathUtils.lerp(a.padY,b.padY,t);
            f.padZ=T.MathUtils.lerp(a.padZ,b.padZ,t);
          }
          letter.visible=!reveal&&!lowering&&!clearing;
          usedMail.visible=reveal||clearing;
          hand.visible=lowering||clearing;
          hand.position.set(.10,f.padY+.20,f.padZ+.21+.14*(1-t));
          letter.position.x=f.x;
          stamp.position.set(f.padX,f.padY-.019,f.padZ);
          const a=new T.Vector3(.05,.244,-.22);
          const b=new T.Vector3(f.padX,f.padY+.145,f.padZ-.02);
          const delta=b.clone().sub(a);
          rack.position.copy(a).addScaledVector(delta,.5);
          rack.scale.z=delta.length();
          rack.quaternion.setFromUnitVectors(new T.Vector3(0,0,1),delta.normalize());
          mark.visible=!!f.mark;
          if(f.mark) {
            const {startX,endX,minZ,maxZ}=f.mark;
            mark.position.set((startX+endX)/2,.020,(minZ+maxZ)/2);
            mark.scale.set(endX-startX,.002,maxZ-minZ);
          }
        },
        camera(camera) {
          if(shot.effect==='letters_hook'){
            camera.position.set(focusX-.52,3.08,1.67);
            camera.lookAt(focusX-.49,1.02,.46);
          } else if(shot.effect==='letters_lower'||shot.effect==='letters_clear'){
            camera.position.set(focusX+.90,2.30,2.38);
            camera.lookAt(focusX+.05,1.28,.31);
          } else {
            camera.position.set(focusX+.04,6.14,4.83);
            camera.lookAt(focusX,1.11,.17);
          }
        }
      };
    }
  };
}
