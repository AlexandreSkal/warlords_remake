import renderDesign from '../components/legacy-design.js';

export default function render({ race, unit }) {
  return renderDesign('races', race, unit);
}
