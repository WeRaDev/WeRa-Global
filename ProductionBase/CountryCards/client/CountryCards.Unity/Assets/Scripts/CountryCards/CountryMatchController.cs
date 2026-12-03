using System.Collections.Generic;
using Tools.UI.Card;
using UnityEngine;

namespace CountryCards.Client
{
    /// <summary>
    /// Integrates upstream Tools.UI.Card (UiPlayerHand, UiCardParameters, UiCardGraveyard)
    /// with CountryCards 2014 rules (1->10 mana, 7-board limit, Hero Power, Minion vs Spell routing).
    /// </summary>
    public class CountryMatchController : MonoBehaviour
    {
        [SerializeField] CountryCardDatabase database;
        [SerializeField] UiPlayerHand playerHand;
        [SerializeField] CountryBoardZone playerBoard;
        [SerializeField] UiCardGraveyard graveyard;
        [SerializeField] UiCardParameters cardParameters;
        [SerializeField] GameObject cardPrefab;
        [SerializeField] Transform deckOrigin;

        public int TurnNumber { get; private set; }
        public int CurrentMana { get; private set; }
        public int MaxMana { get; private set; }
        public int HeroHealth { get; private set; } = 30;
        public int HeroArmor { get; private set; }
        public bool HeroPowerUsed { get; private set; }

        readonly List<CardDefinitionDto> drawPile = new List<CardDefinitionDto>();

        void Start()
        {
            database.LoadFromResources();
            ApplyParametersSnapshot();
            StartMatchAs("us");
        }

        public void ApplyParametersSnapshot()
        {
            var snap = database.ParametersSnapshot;
            if (snap == null || cardParameters == null)
                return;

            cardParameters.DisabledAlpha = snap.disabledAlpha;
            cardParameters.HoverHeight = snap.hoverHeight;
            cardParameters.HoverRotation = snap.hoverRotation;
            cardParameters.HoverScale = snap.hoverScale;
            cardParameters.HoverSpeed = snap.hoverSpeed;
            cardParameters.Height = snap.height;
            cardParameters.BentAngle = snap.bentAngle;
            cardParameters.MovementSpeed = snap.movementSpeed;
            cardParameters.RotationSpeed = snap.rotationSpeed;
            cardParameters.RotationSpeedP2 = snap.rotationSpeedP2;
            cardParameters.ScaleSpeed = snap.scaleSpeed;
            cardParameters.StartSizeWhenDraw = snap.startSizeWhenDraw;
        }

        public void StartMatchAs(string countryId)
        {
            drawPile.Clear();
            var side = countryId == "ru" ? database.Matchup.ru_deck : database.Matchup.us_deck;
            drawPile.AddRange(database.ExpandDeck(side));
            Shuffle(drawPile);

            TurnNumber = 0;
            HeroHealth = 30;
            HeroArmor = 0;
            MaxMana = 0;

            for (var i = 0; i < 3; i++)
                DrawCard();

            BeginTurn();
        }

        public void BeginTurn()
        {
            TurnNumber++;
            MaxMana = Mathf.Min(10, MaxMana + 1);
            CurrentMana = MaxMana;
            HeroPowerUsed = false;
            DrawCard();
            RefreshHandAffordability();
        }

        public void DrawCard()
        {
            if (drawPile.Count == 0 || playerHand.Cards.Count >= 10)
                return;

            var next = drawPile[0];
            drawPile.RemoveAt(0);

            var go = Instantiate(cardPrefab, deckOrigin != null ? deckOrigin.position : Vector3.zero, Quaternion.identity);
            var view = go.GetComponent<CountryCardView>() ?? go.AddComponent<CountryCardView>();
            view.Bind(next);

            var uiCard = go.GetComponent<IUiCard>();
            playerHand.AddCard(uiCard);
            RefreshHandAffordability();
        }

        public bool TryPlayFromHand(IUiCard uiCard)
        {
            var view = uiCard.gameObject.GetComponent<CountryCardView>();
            if (view == null || view.Definition == null)
                return false;

            var def = view.Definition;
            if (def.cost > CurrentMana)
                return false;
            if (def.type == "minion" && playerBoard != null && !playerBoard.HasRoom)
                return false;

            CurrentMana -= def.cost;
            playerHand.RemoveCard(uiCard);
            playerHand.EnableCards();

            if (def.type == "minion" && playerBoard != null)
            {
                playerBoard.AddCard(uiCard);
            }
            else if (graveyard != null)
            {
                graveyard.AddCard(uiCard);
            }
            else
            {
                uiCard.Discard();
            }

            RefreshHandAffordability();
            return true;
        }

        public void RefreshHandAffordability()
        {
            var boardCount = playerBoard != null ? playerBoard.Cards.Count : 0;
            foreach (var card in playerHand.Cards)
            {
                var view = card.gameObject.GetComponent<CountryCardView>();
                view?.RefreshPlayability(CurrentMana, boardCount);
            }
        }

        static void Shuffle<T>(IList<T> list)
        {
            for (var i = list.Count - 1; i > 0; i--)
            {
                var j = Random.Range(0, i + 1);
                var tmp = list[i];
                list[i] = list[j];
                list[j] = tmp;
            }
        }
    }
}
