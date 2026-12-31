import { useRef, useState } from "react";
import CardSwap, { Card } from "@/components/reactbits/CardSwap";
import { Button } from "@/components/ui/button";
import { fiveStages } from "@/data/site";

interface CardSwapHandle {
  goToIndex: (index: number) => void;
}

export default function DisciplinesStage() {
  const [active, setActive] = useState(0);
  const swapRef = useRef<CardSwapHandle | null>(null);

  const selectStep = (index: number) => {
    setActive(index);
    swapRef.current?.goToIndex(index);
  };

  return (
    <div className="disc-split">
      <div className="disc-split__left disc-swap-wrap">
        <CardSwap
          ref={swapRef}
          width={480}
          height={410}
          cardDistance={36}
          verticalDistance={38}
          depth={80}
          skewAmount={3}
          visibleCards={4}
          delay={4500}
          autoplay={true}
          pauseOnHover={true}
          draggable={true}
          onChange={(index: number) => setActive(index)}
        >
          {fiveStages.map((d) => (
            <Card key={d.name}>
              <article className="disc-card">
                <div className="disc-card__top">
                  <h3 className="disc-card__name">{d.name}</h3>
                  <span className="disc-card__verb">{d.verb}</span>
                </div>
                <p className="disc-card__full">{d.full}</p>
                <p className="disc-card__job">{d.job}</p>
                <dl className="disc-card__meta">
                  <div>
                    <dt>Signal</dt>
                    <dd>{d.signal}</dd>
                  </div>
                  <div>
                    <dt>Timeline</dt>
                    <dd>{d.timeline}</dd>
                  </div>
                </dl>
              </article>
            </Card>
          ))}
        </CardSwap>
      </div>

      <div className="disc-split__right">
        <h2 id="disciplines-title" className="t-section">
          Five stages. One traceable chain.
        </h2>
        <p className="t-body disc-split__desc">
          A planning run moves from a rough request to a verified handoff.
          Arc Specs keeps scope proportional to risk and refuses to hide
          assumptions; drag, click, or pick a stage below to inspect how each
          one works.
        </p>

        <div className="disc-pills" role="tablist" aria-label="Five stages">
          {fiveStages.map((d, index) => (
            <Button
              key={d.name}
              type="button"
              role="tab"
              variant="pill"
              size="sm"
              active={active === index}
              aria-selected={active === index}
              onClick={() => selectStep(index)}
            >
              {d.name}
            </Button>
          ))}
        </div>
      </div>
    </div>
  );
}
